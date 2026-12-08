"""Regenerate publication-only thumbnail assets from immutable original artwork.
Run with Python + Pillow; emitted data/fixtures contain only repository-relative paths.
"""
from pathlib import Path
from PIL import Image, ImageOps
import gc
import hashlib
import json
import re
import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'images/optimized/publications'
OUT.mkdir(parents=True, exist_ok=True)
SOURCE = ROOT / '_pages/includes/pub.md'
text = re.sub(r'{%\s*comment\s*%}.*?{%\s*endcomment\s*%}', '', SOURCE.read_text(), flags=re.S)
tags = list(re.finditer(r"<img\b[^>]*src='(images/publication/[^']+)'[^>]*>", text))
assert len(tags) == 40 and len({m[1] for m in tags}) == 40
home = json.loads((ROOT / 'tests/fixtures/homepage_image_assets.json').read_text())
reusable = {}
for row in home['variants']:
    if row['name'] != 'avatar':
        reusable.setdefault(row['source'], []).append(row)
manifest = {'sources': [], 'variants': [], 'notes': 'Original artwork is immutable. Lossless refers to decoded resized reference; animated frames/timestamps retain source timeline.'}
data = []

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def persist():
    (ROOT / '_data/publication_images.yml').write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True))
    (ROOT / 'tests/fixtures/publication_image_assets.json').write_text(json.dumps(manifest, indent=2) + '\n')

def add_asset(path, source, width, height, encoding, frames=1, durations=None, loop=None, poster_frame=None):
    row = {'path':str(path.relative_to(ROOT)), 'source':source, 'width':width, 'height':height,
           'bytes':path.stat().st_size, 'sha256':digest(path), 'encoding':encoding, 'frames':frames}
    if durations is not None:
        row.update({'durations_ms':durations, 'duration_ms':sum(durations), 'loop':loop})
    if poster_frame is not None:
        row['source_frame'] = poster_frame
    return row

for position, match in enumerate(tags, 1):
    relative = match[1]
    src = ROOT / relative
    with Image.open(src) as original:
        width, height = original.size
        count = getattr(original, 'n_frames', 1)
        durations = []
        loop = original.info.get('loop')
        if count > 1:
            for index in range(count):
                original.seek(index)
                durations.append(original.info['duration'])
        source_row = {'path':relative, 'sha256':digest(src), 'bytes':src.stat().st_size,
                      'width':width, 'height':height, 'frames':count}
        if count > 1:
            source_row.update({'durations_ms':durations, 'duration_ms':sum(durations), 'loop':loop})
    manifest['sources'].append(source_row)
    alt = re.search(r'alt=[\"\x27]([^\"\x27]*)', match[0])
    entry = {'source':relative, 'original_tag':match[0], 'alt':alt[1] if alt else '',
             'width':width, 'height':height, 'sources':[]}
    selected = []
    if relative in reusable:
        selected = [dict(row) for row in reusable[relative]]
    elif count == 1 and src.suffix.lower() != '.webp':
        with Image.open(src) as raw:
            normalized = ImageOps.exif_transpose(raw)
            alpha = 'A' in normalized.getbands() or 'transparency' in normalized.info
            normalized = normalized.convert('RGBA' if alpha else 'RGB')
            widths = {min(w, normalized.width) for w in [320, 640, 960]}
            if normalized.width <= 1600:
                widths.add(normalized.width)
            candidates = []
            for w in sorted(widths):
                h = round(normalized.height*w/normalized.width)
                reference = normalized.resize((w,h), Image.Resampling.LANCZOS)
                path = OUT / (src.stem.lower() + '-' + str(w) + '.webp')
                reference.save(path, format='WEBP', lossless=True, exact=True, method=4)
                with Image.open(path) as decoded:
                    assert decoded.convert(normalized.mode).tobytes() == reference.tobytes()
                if path.stat().st_size < src.stat().st_size:
                    candidates.append(add_asset(path, relative, w, h, 'lossless-resized'))
                else:
                    path.unlink()
            # Omit candidates dominated by a wider, smaller file.
            for row in candidates:
                if any(other['width'] >= row['width'] and other['bytes'] <= row['bytes'] and other is not row for other in candidates):
                    (ROOT / row['path']).unlink()
                else:
                    selected.append(row)
    elif count > 1:
        frames = []
        with Image.open(src) as raw:
            for index in range(count):
                raw.seek(index)
                frames.append(raw.convert('RGBA'))
        for w in sorted({min(320,width),min(640,width)}):
            h = round(height*w/width)
            previews = [frame.resize((w,h), Image.Resampling.LANCZOS) for frame in frames]
            suffix = '-q90' if src.stem.lower() == 'mate' else ''
            path = OUT / (src.stem.lower() + '-' + str(w) + suffix + '.webp')
            lossless = src.stem.lower() == 'targf_update'
            quality = 90 if src.stem.lower() == 'mate' else 86
            previews[0].save(path, format='WEBP', save_all=True, append_images=previews[1:], duration=durations,
                             loop=loop, lossless=lossless, quality=quality, method=4, allow_mixed=not lossless,
                             minimize_size=True)
            with Image.open(path) as decoded:
                actual = []
                assert getattr(decoded,'n_frames',1) == count, (relative,w,'frame count changed')
                for frame in range(count):
                    decoded.seek(frame)
                    decoded.load()
                    actual.append(decoded.info['duration'])
                assert actual == durations and decoded.info['loop'] == loop
            if path.stat().st_size < src.stat().st_size:
                selected.append(add_asset(path,relative,w,h,'animated-lossless-resized' if lossless else 'animated-quality'+str(quality),count,durations,loop))
            else:
                path.unlink()
            del previews
            gc.collect()
        del frames
        gc.collect()
    # Avoid delivering an undersized derivative when the original is already efficient.
    if selected and max(row['width'] for row in selected) < min(width, 400):
        for row in selected:
            candidate = ROOT / row['path']
            if candidate.parent == OUT:
                candidate.unlink()
        selected = []
    if count > 1:
        # Retain an authentic still for reduced-motion visitors, including useful plot state for TarGF.
        poster_index = 45 if src.stem.lower() == 'targf_update' else 0
        if relative == 'images/publication/unrealcv.gif':
            poster_path = ROOT / 'images/publication/unrealcv-still.webp'
            poster_index = 0
        else:
            poster_path = OUT / (src.stem.lower() + '-still.webp')
            with Image.open(src) as raw:
                raw.seek(poster_index)
                still = raw.convert('RGBA')
                w = min(400, still.width)
                h = round(still.height*w/still.width)
                still = still.resize((w,h),Image.Resampling.LANCZOS)
                still.save(poster_path,format='WEBP',quality=90,exact=True,method=4)
        with Image.open(poster_path) as still:
            poster = add_asset(poster_path,relative,still.width,still.height,'poster-quality90',poster_frame=poster_index)
        entry['still'] = str(poster_path.relative_to(ROOT))
        manifest['variants'].append(poster)
    for row in sorted(selected,key=lambda r:r['width']):
        entry['sources'].append({'path':row['path'],'width':row['width']})
        manifest['variants'].append(row)
    if not selected:
        entry['optimization_note'] = 'Original is already efficient at its available resolution; retained with lazy loading and reserved geometry.'
    data.append(entry)
    persist()
    print(str(position)+'/40 '+relative+' => '+str(len(selected))+' responsive candidates',flush=True)
assert len(data)==40 and len({r['source'] for r in data})==40
assert len({r['path'] for r in manifest['variants']})==len(manifest['variants'])
print('Verified 40 unique publication identities and all generated asset metadata.',flush=True)
