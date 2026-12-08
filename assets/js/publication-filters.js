/* Inclusive publication-year ranges, intersected with one research topic. */
(function () {
  'use strict';
  var topicNames = {
    all: 'All areas',
    embodied: 'Embodied AI',
    vision: 'Computer Vision',
    'self-improving': 'Self-Improving Agents',
    social: 'Social Intelligence',
    tools: 'Tools & Benchmarks'
  };

  function boundedYear(value, fallback, min, max) {
    var year = Number(value);
    if (String(value).trim() === '' || !isFinite(year)) return fallback;
    return Math.max(min, Math.min(max, Math.floor(year)));
  }

  function normalizeRange(from, to, min, max, changed) {
    from = boundedYear(from, min, min, max);
    to = boundedYear(to, max, min, max);
    if (from > to) {
      if (changed === 'to') from = to;
      else to = from;
    }
    return {from: from, to: to};
  }

  function matchesPublication(paper, from, to, topic) {
    return paper.year >= from && paper.year <= to &&
      (topic === 'all' || paper.topics.indexOf(topic) !== -1);
  }

  function init(doc) {
    var root = doc.getElementById('publication-browser');
    var controls = doc.getElementById('publication-filters');
    if (!root || !controls || controls.getAttribute('data-ready') === 'true') return;
    var fromSelect = doc.getElementById('publication-year-from');
    var toSelect = doc.getElementById('publication-year-to');
    var status = doc.getElementById('publication-filter-status');
    var empty = doc.getElementById('publication-empty');
    var reset = doc.getElementById('publication-reset');
    if (!fromSelect || !toSelect || !status || !empty || !reset) return;
    var cards = Array.prototype.slice.call(root.querySelectorAll('.paper-box'));
    var groups = Array.prototype.slice.call(root.querySelectorAll('.publication-year-group'));
    var buttons = Array.prototype.slice.call(controls.querySelectorAll('[data-publication-topic]'));
    if (!cards.length || !groups.length || !buttons.length) return;
    var papers = cards.map(function (node) {
      var rawTopics = node.getAttribute('data-publication-topics');
      return {
        node: node,
        year: Number(node.getAttribute('data-publication-year')),
        // An explicit empty list is valid: retain unclassified work in All/year views.
        topics: rawTopics === null ? null : (rawTopics.trim() ? rawTopics.trim().split(/\s+/) : [])
      };
    });
    // Fail open to the complete static bibliography if metadata is incomplete.
    if (papers.some(function (paper) {
      return !isFinite(paper.year) || paper.year < 1900 || paper.year > 2100 ||
        Math.floor(paper.year) !== paper.year || !paper.topics || paper.topics.some(function (topic) {
          return topic === 'all' || !Object.prototype.hasOwnProperty.call(topicNames, topic);
        });
    })) return;
    var years = papers.map(function (paper) { return paper.year; });
    var min = Math.min.apply(null, years);
    var max = Math.max.apply(null, years);
    var topic = 'all';
    for (var year = max; year >= min; year -= 1) {
      [fromSelect, toSelect].forEach(function (select) {
        var option = doc.createElement('option');
        option.value = String(year);
        option.textContent = String(year);
        select.appendChild(option);
      });
    }
    fromSelect.value = String(min);
    toSelect.value = String(max);

    function apply(changed) {
      var range = normalizeRange(fromSelect.value, toSelect.value, min, max, changed);
      fromSelect.value = String(range.from);
      toSelect.value = String(range.to);
      var count = 0;
      papers.forEach(function (paper) {
        var match = matchesPublication(paper, range.from, range.to, topic);
        paper.node.hidden = !match;
        if (match) count += 1;
      });
      groups.forEach(function (group) {
        group.hidden = !Array.prototype.some.call(group.querySelectorAll('.paper-box'), function (node) {
          return !node.hidden;
        });
      });
      buttons.forEach(function (button) {
        button.setAttribute('aria-pressed', String(button.getAttribute('data-publication-topic') === topic));
      });
      empty.hidden = count !== 0;
      status.textContent = count + (count === 1 ? ' publication' : ' publications') + ' · ' +
        (range.from === range.to ? range.from : range.from + '–' + range.to) + ' · ' + topicNames[topic];
    }

    buttons.forEach(function (button) {
      button.addEventListener('click', function () {
        var next = button.getAttribute('data-publication-topic');
        if (!Object.prototype.hasOwnProperty.call(topicNames, next)) return;
        topic = next;
        apply();
      });
    });
    fromSelect.addEventListener('change', function () { apply('from'); });
    toSelect.addEventListener('change', function () { apply('to'); });
    reset.addEventListener('click', function () {
      topic = 'all';
      fromSelect.value = String(min);
      toSelect.value = String(max);
      apply();
    });
    apply();
    controls.setAttribute('data-ready', 'true');
    controls.hidden = false;
  }

  if (typeof module === 'object' && module.exports) {
    module.exports = {normalizeRange: normalizeRange, matchesPublication: matchesPublication, init: init};
  }
  if (typeof document !== 'undefined') {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { init(document); });
    else init(document);
  }
}());
