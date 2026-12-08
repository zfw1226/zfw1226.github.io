'use strict';
var assert = require('assert');
var api = require('../assets/js/publication-filters.js');
var count = 0;
function equal(actual, expected) { assert.deepStrictEqual(actual, expected); count += 1; }
var normalize = api.normalizeRange;
equal(normalize(2017, 2027, 2017, 2027, 'from'), {from: 2017, to: 2027});
equal(normalize(2024, 2026, 2017, 2027, 'from'), {from: 2024, to: 2026});
equal(normalize(2026, 2026, 2017, 2027, 'to'), {from: 2026, to: 2026});
equal(normalize(2026, 2024, 2017, 2027, 'from'), {from: 2026, to: 2026});
equal(normalize(2026, 2024, 2017, 2027, 'to'), {from: 2024, to: 2024});
equal(normalize(2000, 2050, 2017, 2027, 'from'), {from: 2017, to: 2027});
equal(normalize('', '', 2017, 2027, 'from'), {from: 2017, to: 2027});
equal(normalize('invalid', NaN, 2017, 2027, 'to'), {from: 2017, to: 2027});
equal(normalize('2023', '2025', 2017, 2027, 'from'), {from: 2023, to: 2025});
var paper = {year: 2025, topics: ['embodied', 'self-improving']};
equal(api.matchesPublication(paper, 2025, 2025, 'all'), true);
equal(api.matchesPublication(paper, 2024, 2025, 'embodied'), true);
equal(api.matchesPublication(paper, 2025, 2026, 'self-improving'), true);
equal(api.matchesPublication(paper, 2026, 2027, 'all'), false);
equal(api.matchesPublication(paper, 2017, 2024, 'self-improving'), false);
equal(api.matchesPublication(paper, 2024, 2026, 'social'), false);
equal(api.matchesPublication({year: NaN, topics: ['embodied']}, 2017, 2027, 'all'), false);
equal(api.matchesPublication({year: 2027, topics: ['tools']}, 2017, 2027, 'tools'), true);
equal(api.matchesPublication({year: 2017, topics: ['tools']}, 2017, 2027, 'tools'), true);
equal(api.matchesPublication({year: 2024, topics: []}, 2020, 2027, 'all'), true);
equal(api.matchesPublication({year: 2024, topics: []}, 2020, 2027, 'social'), false);
var allFiveTopics = {year: 2026, topics: ['embodied', 'social', 'vision', 'self-improving', 'tools']};
allFiveTopics.topics.forEach(function (topic) {
  equal(api.matchesPublication(allFiveTopics, 2025, 2027, topic), true);
});
// Integration contract: intentional empty membership must not disable the filters.
function node(attrs) {
  return {attrs: attrs || {}, hidden: false, events: {}, options: [], value: '',
    getAttribute: function (k) { return Object.prototype.hasOwnProperty.call(this.attrs, k) ? this.attrs[k] : null; },
    setAttribute: function (k, v) { this.attrs[k] = v; },
    addEventListener: function (name, fn) { this.events[name] = fn; },
    appendChild: function (child) { this.options.push(child); }};
}
function fixture(extraTopics) {
  var normal = node({'data-publication-year': '2026', 'data-publication-topics': 'embodied'});
  var extra = node({'data-publication-year': '2024'});
  if (extraTopics !== null) extra.attrs['data-publication-topics'] = extraTopics;
  var all = node({'data-publication-topic': 'all'}), embodied = node({'data-publication-topic': 'embodied'});
  var controls = node(); controls.hidden = true;
  controls.querySelectorAll = function () { return [all, embodied]; };
  var root = node();
  var groups = [normal, extra].map(function (paper) { var g = node(); g.querySelectorAll = function () { return [paper]; }; return g; });
  root.querySelectorAll = function (selector) { return selector === '.paper-box' ? [normal, extra] : groups; };
  var ids = {'publication-browser': root, 'publication-filters': controls,
    'publication-year-from': node(), 'publication-year-to': node(), 'publication-filter-status': node(),
    'publication-empty': node(), 'publication-reset': node()};
  return {doc: {getElementById: function (id) { return ids[id]; }, createElement: function () { return node(); }},
    ids: ids, normal: normal, extra: extra, all: all, embodied: embodied};
}
var mixed = fixture(''); api.init(mixed.doc);
equal(mixed.ids['publication-filters'].hidden, false);
equal(mixed.extra.hidden, false);
mixed.embodied.events.click(); equal(mixed.normal.hidden, false); equal(mixed.extra.hidden, true);
mixed.ids['publication-reset'].events.click(); equal(mixed.extra.hidden, false);
mixed.ids['publication-year-to'].value = '2024'; mixed.ids['publication-year-to'].events.change();
equal(mixed.extra.hidden, false); equal(mixed.normal.hidden, true);
var missing = fixture(null); api.init(missing.doc); equal(missing.ids['publication-filters'].hidden, true); equal(missing.extra.hidden, false);
var unknown = fixture('not-an-approved-domain'); api.init(unknown.doc); equal(unknown.ids['publication-filters'].hidden, true); equal(unknown.extra.hidden, false);
console.log(count + ' publication range/topic assertions passed');
