(function () {
  'use strict';
  function init() {
    var nav = document.getElementById('primary-nav');
    if (!nav || nav.getAttribute('data-nav-ready') === 'true') return;
    var header = nav.closest('.site-masthead');
    var toggle = nav.querySelector('.site-nav-toggle');
    var list = document.getElementById('site-nav-links');
    if (!header || !toggle || !list) return;
    var links = Array.prototype.slice.call(list.querySelectorAll('[data-nav-link]'));
    var compact = window.matchMedia('(max-width: 68rem)');
    var reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
    var open = false;
    function setOpen(value, restoreFocus) {
      open = value;
      nav.classList.toggle('is-open', open);
      toggle.setAttribute('aria-expanded', String(open));
      toggle.setAttribute('aria-label', open ? 'Close navigation' : 'Open navigation');
      toggle.querySelector('.site-nav-toggle-text').textContent = open ? 'Close' : 'Menu';
      if (restoreFocus) toggle.focus();
      scheduleCurrent();
    }
    function markCurrent(active, kind) {
      links.forEach(function (link) {
        if (link === active) link.setAttribute('aria-current', kind);
        else link.removeAttribute('aria-current');
      });
    }
    var sections = [];
    links.forEach(function (link) {
      var url = new URL(link.href, window.location.href);
      if (url.origin !== location.origin || url.pathname !== location.pathname) return;
      if (!url.hash) {
        markCurrent(link, 'page');
        return;
      }
      var target = document.getElementById(decodeURIComponent(url.hash.slice(1)));
      if (target) sections.push({link: link, target: target});
    });
    var pending = false;
    function updateCurrent() {
      pending = false;
      // Expanding the menu must not change the section indicator by changing header height.
      if (!sections.length || open) return;
      var boundary = header.getBoundingClientRect().height + 96;
      var active = sections[0];
      sections.forEach(function (section) {
        if (section.target.getBoundingClientRect().top <= boundary) active = section;
      });
      if (window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 4) {
        active = sections[sections.length - 1];
      }
      markCurrent(active.link, 'location');
    }
    function scheduleCurrent() {
      if (!pending) {
        pending = true;
        window.requestAnimationFrame(updateCurrent);
      }
    }
    toggle.addEventListener('click', function () { setOpen(!open, false); });
    header.addEventListener('click', function (event) {
      var link = event.target.closest('a');
      if (!link || event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      var url = new URL(link.href, location.href);
      setOpen(false, false);
      if (url.origin !== location.origin || url.pathname !== location.pathname || !url.hash) return;
      var target = document.getElementById(decodeURIComponent(url.hash.slice(1)));
      if (!target) return;
      // Override the legacy theme's generic -20px smooth-scroll offset for this masthead.
      event.preventDefault();
      event.stopImmediatePropagation();
      history.pushState(null, '', url.pathname + url.search + url.hash);
      if (!target.hasAttribute('tabindex')) target.setAttribute('tabindex', '-1');
      target.focus({preventScroll: true});
      target.scrollIntoView({behavior: reduced.matches ? 'auto' : 'smooth', block: 'start'});
      scheduleCurrent();
    }, true);
    document.addEventListener('click', function (event) {
      if (open && !header.contains(event.target)) setOpen(false, false);
    });
    document.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && open) {
        event.preventDefault();
        setOpen(false, true);
      }
    });
    function changedMode() { if (!compact.matches) setOpen(false, false); scheduleCurrent(); }
    if (compact.addEventListener) compact.addEventListener('change', changedMode);
    else compact.addListener(changedMode);
    window.addEventListener('scroll', scheduleCurrent, {passive: true});
    window.addEventListener('resize', scheduleCurrent);
    window.addEventListener('hashchange', scheduleCurrent);
    window.addEventListener('load', scheduleCurrent);
    toggle.hidden = false;
    nav.setAttribute('data-nav-ready', 'true');
    header.classList.add('nav-enhanced');
    updateCurrent();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
