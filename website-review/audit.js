/* What a page will not tell you by looking at it.
 *
 * Paste the whole file into a browser console on the page you are reviewing,
 * or hand the auditPage function to Playwright. It changes nothing and stores
 * nothing; it reads the page as rendered and returns what it found.
 *
 *   const report = auditPage();
 *   console.table(report.contrast);
 *
 * Every threshold below is the published minimum rather than an opinion:
 * 4.5:1 for body text, 3:1 for large text, 24px for anything tappable.
 */

function auditPage(options) {
  var opts = options || {};
  // Selectors to leave out, for text sitting over a photograph where a
  // computed background colour means nothing.
  var skip = opts.skip || [];

  function channel(v) {
    v = v / 255;
    return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
  }

  function luminance(colour) {
    var p = colour.match(/[\d.]+/g);
    if (!p) return 0;
    return 0.2126 * channel(+p[0]) + 0.7152 * channel(+p[1]) + 0.0722 * channel(+p[2]);
  }

  function ratio(a, b) {
    var x = luminance(a), y = luminance(b);
    return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05);
  }

  // The nearest ancestor that paints a background.
  function backgroundOf(el) {
    var n = el;
    while (n && n !== document.documentElement) {
      var c = getComputedStyle(n).backgroundColor;
      if (c && !/rgba\(0, 0, 0, 0\)|transparent/.test(c)) return c;
      n = n.parentElement;
    }
    return getComputedStyle(document.body).backgroundColor || 'rgb(255, 255, 255)';
  }

  function ownText(el) {
    var out = '';
    for (var i = 0; i < el.childNodes.length; i++) {
      if (el.childNodes[i].nodeType === 3) out += el.childNodes[i].textContent;
    }
    return out.trim();
  }

  var contrast = [], targets = [], sizes = {}, weights = {}, spacing = {};
  var skipped = 0;

  document.querySelectorAll('body *').forEach(function (el) {
    var cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden') return;

    // Spacing and type inventory, from everything that renders.
    [cs.paddingTop, cs.paddingBottom, cs.marginTop, cs.marginBottom, cs.rowGap, cs.columnGap]
      .forEach(function (v) {
        var n = parseFloat(v);
        if (n > 0 && n < 200) spacing[Math.round(n)] = (spacing[Math.round(n)] || 0) + 1;
      });

    var text = ownText(el);
    if (!text) return;
    sizes[cs.fontSize] = (sizes[cs.fontSize] || 0) + 1;
    weights[cs.fontWeight] = (weights[cs.fontWeight] || 0) + 1;

    if (text.length < 3) return;
    for (var i = 0; i < skip.length; i++) {
      if (el.closest(skip[i])) { skipped++; return; }
    }

    var bg = backgroundOf(el);
    var r = ratio(cs.color, bg);
    var size = parseFloat(cs.fontSize);
    var large = size >= 24 || (size >= 18.66 && parseInt(cs.fontWeight, 10) >= 700);
    var need = large ? 3 : 4.5;
    if (r < need - 0.01) {
      contrast.push({
        text: text.slice(0, 40), size: +size.toFixed(1),
        colour: cs.color, background: bg,
        ratio: +r.toFixed(2), needs: need
      });
    }
  });

  document.querySelectorAll('a, button, input, select, textarea, [role=button]').forEach(function (el) {
    var b = el.getBoundingClientRect();
    if (b.width === 0 || b.height === 0) return;
    if (getComputedStyle(el).display === 'none') return;
    if (Math.min(b.width, b.height) < 24) {
      targets.push({
        text: (el.textContent.trim() || el.getAttribute('aria-label') || el.className || el.tagName).slice(0, 36),
        width: Math.round(b.width), height: Math.round(b.height)
      });
    }
  });

  // One failing colour pair usually explains dozens of failing elements, so
  // report the pairs and let the count speak.
  var pairs = {};
  contrast.forEach(function (c) {
    var key = c.colour + ' on ' + c.background;
    if (!pairs[key]) pairs[key] = { colour: c.colour, background: c.background, worst: c.ratio, count: 0, example: c.text };
    pairs[key].count++;
    if (c.ratio < pairs[key].worst) pairs[key].worst = c.ratio;
  });

  var root = document.documentElement;
  return {
    width: window.innerWidth,
    contrast: contrast,
    contrastPairs: Object.keys(pairs).map(function (k) { return pairs[k]; }),
    contrastSkipped: skipped,
    smallTargets: targets,
    distinctTextSizes: Object.keys(sizes).length,
    textSizes: sizes,
    weights: weights,
    distinctSpacing: Object.keys(spacing).length,
    horizontalOverflow: root.scrollWidth - root.clientWidth,
    headings: document.querySelectorAll('h1').length,
    summary: [
      contrast.length + ' text elements below the contrast minimum, from ' +
        Object.keys(pairs).length + ' colour pair(s)',
      targets.length + ' target(s) under 24px',
      Object.keys(sizes).length + ' distinct text sizes',
      Object.keys(spacing).length + ' distinct spacing values',
      (root.scrollWidth - root.clientWidth) + 'px of horizontal overflow',
      document.querySelectorAll('h1').length + ' h1 element(s)'
    ].join('\n')
  };
}

if (typeof module !== 'undefined') module.exports = { auditPage: auditPage };
