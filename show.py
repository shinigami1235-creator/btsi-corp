"""How products are shown: lit stages, the equipment rack and the product page.

build.py passes itself in as b, the same way home.py works.
Cut-outs come from tools/cutouts.py. A product without one shows its photo.
"""
import os
import re

import content as C

SCREENS = {"9x2", "aero-8000", "emlab", "ip-audio", "iplay", "iprobe", "iprofiler", "pathfinder-routing-control",
           "playbox-ingest-recorder", "playbox-media-gateway", "playbox-ts-time-delay", "winai", "winlogger",
           "winsales", "x2", "sst"}
LOGOS = {"adbox", "airbox", "capturebox", "cloudair", "databox", "listbox", "mpm", "productionairbox", "safebox",
         "socialmediabox", "titlebox", "playbox-cloud2tv", "music", "on-air", "playout", "traffic"}
# Wide products that do not bolt into a rack.
NOT_RACK = {"mika-desktop-mic-arm", "axia-quasar", "iq-aoip-mixing-console", "sunwood-grooved-panel", "telos-infinity-beltpack", "tv-mic-arm", "comrex-bric-link-iii",
            "studio-control-panels", "telos-infinity-dashboard", "tsda-sensors", "eitv-lr-cc-inserter", "tsda-flex-lite"}
WORDS = {"omnia-9-audio-processor": "Omnia.9", "omnia11": "Omnia.11", "playbox-cloud2tv": "Cloud2TV", "xnodes": "xNodes",
         "xswitch": "xSwitch", "9x2": "9X/2", "r1": "R/1", "r2": "R/2", "x2": "X/2", "aldena-acf-02-02-218": "ACF.02",
         "aldena-asr-03-02-318": "ASR.03", "aldena-atu-08-07-42x": "ATU.08", "fm-digital-transmitter": "Indium", "high-power": "Indium", "medium-power": "Elenos", "fm-solar-renewable": "Solar",
         "fm-transmitters-20w-2000w": "Elenos", "ecos": "ECOS", "mpm": "Playout", "ip-audio": "AES67", "ip-tablet": "IP-Tablet",
         "routing-control-panels": "Control", "studio-control-panels": "Control", "pathfinder-core-pro": "Pathfinder",
         "sunwood-cnc-pet-panel": "Hexagon", "sunwood-grooved-panel": "Grooved", "sunwood-silent-booth-ml": "Booth ML",
         "sunwood-silent-booth-pod": "Pod", "sunwood-silent-booth-s": "Booth S", "tsda-sensors": "Sensors",
         "tsda-snmp-hub": "SNMP Hub", "tsda-flex-lite": "Flex Lite", "telos-infinity-beltpack": "Infinity",
         "vhf-band-fm": "Band FM", "vhf-band-i": "Band I", "vhf-band-iii": "Band III", "uhf-band": "UHF",
         "xda-touch": "X.DA", "telos-vx-duo": "VX Duo", "telos-vx-enterprise": "VX", "vx-prime-broadcast-voip": "VX Prime",
         "omnia-xii": "XII", "9sg": "9sg", "voco8": "VOCO 8", "mika-desktop-mic-arm": "m!ka", "mic-arm": "m!ka",
         "tv-mic-arm": "m!ka", "eitv-isdbt-dual-encoder": "ISDB-T", "eitv-lr-cc-inserter": "LR CC", "zip-one": "Z/IP ONE",
         "comrex-access-nx": "ACCESS", "comrex-access-rack": "ACCESS", "videoflow-gateway": "Gateway",
         "videoflow-compact-gateway": "Gateway", "anywave-atsc": "ATSC 3.0", "sst": "SST", "xstream": "Xstream",
         "iport": "iPort", "axia-altus-se": "Altus", "playbox-ts-time-delay": "Delay", "playbox-ingest-recorder": "Ingest",
         "playbox-media-gateway": "Gateway", "anywave-granite": "Granite", "upmax-v4-d": "UPMAX", "dnr-airmate-8": "Airmate"}

PATH = [
    ("Studio", "axia-quasar", "networked-radio-consoles",
     {"networked-radio-consoles", "audio-mixers", "mic-arm", "signaling-device", "broadcast-telephone-systems", "ip-intercom",
      "audio-interfaces-routing-control", "axia-software", "microphone-processing"}),
    ("Playout", "playbox-ingest-recorder", "tv-automation", {"tv-automation", "radio-automation"}),
    ("Processing", "omnia-9-audio-processor", "audio-processors",
     {"audio-processors", "tv-loudness-control", "tv-encoders", "streaming-audio-processing-encoding"}),
    ("Studio link", "comrex-access-nx", "audio-codecs", {"audio-codecs", "video-codecs"}),
    ("Transmitter", "teko-cortex", "fm-transmitters",
     {"fm-transmitters", "am-transmitters", "tv-transmitters", "tv-exciters", "fm-remote-control-unit"}),
    ("Antenna", "aldena-asr-03-02-318", "radio-broadcast-antennas",
     {"radio-broadcast-antennas", "tv-broadcast-antennas", "antenna-software"}),
]


def cut(b, slug):
    """(address, width, height) of the cut-out, read from the WebP header."""
    p = os.path.join(b.ASSETS_SRC, "cut", slug + ".webp")
    if b.PRODUCTS.get(slug, {}).get("photo") or not os.path.exists(p):
        return None
    with open(p, "rb") as f:
        h = f.read(30)
    if h[12:16] == b"VP8 ":      # a cut-out with no transparent pixels has the plain header
        return ("/assets/cut/%s.webp" % slug, int.from_bytes(h[26:28], "little") & 0x3FFF, int.from_bytes(h[28:30], "little") & 0x3FFF)
    if h[12:16] != b"VP8X":
        raise ValueError("cannot read the size of " + p)
    return ("/assets/cut/%s.webp" % slug, 1 + int.from_bytes(h[24:27], "little"), 1 + int.from_bytes(h[27:30], "little"))


def kind(b, slug):
    if slug in LOGOS:
        return "logo"
    if slug in SCREENS:
        return "screen"
    if cut(b, slug):
        return "cut"
    return "photo" if b.product_image(slug) else "none"


def in_rack(b, slug):
    c = cut(b, slug)
    return bool(c) and kind(b, slug) == "cut" and slug not in NOT_RACK and c[1] / c[2] >= 2.2


def shot(b, slug, lazy=True, alt=None):
    k, c = kind(b, slug), cut(b, slug)
    if k == "none":
        return '<span class="shot is-none"><img src="/assets/site/logo-mark.png" alt="" width="160" height="160" loading="lazy"><small>%s</small></span>' % b.e(C.UI["image_pending"])
    src, w, h = c or (b.product_image(slug), 650, 488)
    return '<span class="shot is-%s"><img src="%s" alt="%s" width="%d" height="%d"%s></span>' % (
        k, b.e(src), b.e(b.PRODUCTS[slug]["title"] if alt is None else alt), w, h, ' loading="lazy"' if lazy else "")


def short(b, slug, n=96):
    line = re.split(r"\.(?:\s|$)", b.PRODUCTS[slug]["excerpt"])[0].strip()
    return line if len(line) <= n else line[:n - 3].rsplit(" ", 1)[0] + "..."


def _text(b, slug, line=True):
    br = b.BRAND_OF.get(slug)
    return '%s<span class="card-title">%s</span>%s' % (
        '<span class="chip">%s</span>' % b.e(b.brand_name(br)) if br else "", b.e(b.PRODUCTS[slug]["title"]),
        '<span class="card-line">%s</span>' % b.e(short(b, slug)) if line else "")


def _find(b, slug):
    br = b.BRAND_OF.get(slug)
    return b.e(" ".join([b.PRODUCTS[slug]["title"], b.brand_name(br) if br else ""]
                        + [b.slug_title(c) for c in b.CATS_OF.get(slug, [])]).lower())


def card(b, slug, size=""):
    return '<a class="card%s" href="/products/%s/" data-find="%s"><span class="card-media stage">%s</span><span class="card-body">%s</span></a>' % (
        size, b.e(slug), _find(b, slug), shot(b, slug), _text(b, slug))


def grid(b, slugs):
    """Tiles that fill whole rows of four: a big one, wide ones, then the rest."""
    n = len(slugs)
    if n < 4:
        return '<div class="grid few n%d">%s</div>' % (n, "".join(card(b, s) for s in slugs))
    big, wide = {0: (n >= 8, int(n >= 8)), 1: (True, 0), 2: (False, 2), 3: (False, 1)}[n % 4]
    asp = lambda s: (lambda c: c[1] / c[2] if c and kind(b, s) == "cut" else 0)(cut(b, s))
    size = {}
    if big:
        size[next((s for s in slugs if .8 < asp(s) < 2.2), slugs[0])] = " big"
    for s in sorted((s for s in slugs if s not in size), key=asp, reverse=True)[:wide]:
        size[s] = " wide"
    order = sorted(slugs, key=lambda s: size.get(s) != " big")
    return '<div class="grid">%s</div>' % "".join(card(b, s, size.get(s, "")) for s in order)


def rack(b, slugs):
    return '<div class="rack">%s</div>' % "".join(
        '<a class="unit card" href="/products/%s/" data-find="%s"><span class="bay">%s</span><span class="card-body">%s</span></a>'
        % (b.e(s), _find(b, s), shot(b, s), _text(b, s)) for s in slugs)


def listing(b, slugs, head):
    """One category or brand: rack gear in a rack, everything else on stages."""
    r = [s for s in slugs if in_rack(b, s)]
    if len(r) < 3:
        r = []
    rest = [s for s in slugs if s not in r]
    out = ""
    if r:
        out += '<div class="rack-band"><div class="wrap">%s%s</div></div>' % (head, rack(b, r))
    if rest:
        out += '<div class="wrap tiles">%s%s</div>' % ("" if r else head, grid(b, rest))
    return out


# ------------------------------------------------------------------ product page
UNIT = r"(?:kW|KW|W|RU|%|dB|kbps|Mbps|channels?|faders?|fader channels|lines?|inputs?|outputs?|presets?|bands?|years?|callers?|streams?|programs?|stations?|studios?|hybrids?|slots?)"
FIG = re.compile(r"(?<![\w.-])(\d[\d.,]*(?:\s?(?:to|-)\s?\d[\d.,]*)?\s?%s)(?!\w)" % UNIT)


def facts(paras, features):
    """Three short facts from the manufacturer's own text, ones with a figure first."""
    pool = [f.strip(" *") for f in features] or [x for p in paras for x in re.split(r"(?<=[.])\s+(?=[A-Z])", p)]
    pool = [f for f in pool if 28 <= len(f) <= 125 and not f.isupper() and not f.endswith((":", "?")) and f[0] not in "(\"'"
            and not re.match(r"(?:Thus|However|This|It|They|These|Also|In addition|With this)\b", f)]
    withfig = [f for f in pool if FIG.search(f)]
    pick = (withfig + [f for f in pool if f not in withfig])[:3]
    if len(pick) < 3:
        return []
    out = []
    for f in pick:
        m = FIG.search(f)
        out.append((m.group(1) if m else "", f))
    return out


def word(b, slug):
    if slug in WORDS:
        return WORDS[slug]
    t = b.PRODUCTS[slug]["title"]
    m = re.search(r"\b(\d+)KW\b", t)
    if m:
        return m.group(1) + "kW"
    br = b.brand_name(b.BRAND_OF[slug]) if b.BRAND_OF.get(slug) else ""
    for lead in (br, br.split()[0] if br else "", "Telos Alliance", "PlayBox Neo", "Omnia", "Axia"):
        if lead and t.lower().startswith(lead.lower()) and len(t) > len(lead) + 1:
            t = t[len(lead):].strip(" .")
    return t.split()[0]


def signal_path(b, slug):
    cats = set(b.CATS_OF.get(slug, []))
    here = next((i for i, s in enumerate(PATH) if cats & s[3]), None)
    if here is None:
        return ""
    li = ""
    for i, (name, pick, cat, _) in enumerate(PATH):
        me = i == here
        li += '<li%s><a href="/equipment/%s/#%s"><span class="stop stage">%s</span><b>%s</b></a></li>' % (
            ' class="here" aria-current="step"' if me else "", b.PILLAR_OF_CAT[next(iter(cats & PATH[i][3])) if me else cat],
            next(iter(sorted(cats & PATH[i][3]))) if me else cat, shot(b, slug if me else pick, alt=""), b.e(name))
    return '<section class="chain"><div class="wrap"><h2>%s</h2><ol>%s</ol></div></section>' % (b.e(C.UI["path_heading"]), li)


def product_body(b, slug, crumb, tags, quote):
    p = b.PRODUCTS[slug]
    br = b.BRAND_OF.get(slug)
    paras, features, faq = b.clean_body(p["body"], p["title"], p["excerpt"])
    lede, rest = p["excerpt"], ""
    if len(lede) > 210:
        parts = re.split(r"(?<=[.!])\s+(?=[A-Z])", lede)
        lede = parts.pop(0)
        while parts and len(lede) + len(parts[0]) < 200:
            lede += " " + parts.pop(0)
        rest = " ".join(parts)
        if len(lede) > 260:
            lede, rest = short(b, slug, 200), p["excerpt"]
    if rest and rest not in " ".join(paras):
        paras = [rest] + paras
    # a sentence lifted out of a long text loses its subject, so only a short text gives facts
    fx = facts(paras if sum(map(len, paras)) < 600 else [], features)
    w = word(b, slug)
    half = (len(w) + 1) // 2
    e = b.e

    def more(items, keep, tag):
        cell = lambda xs: "".join("<%s>%s</%s>" % (tag, e(x), tag) for x in xs)
        return cell(items[:keep]), cell(items[keep:])

    a, a2 = more(paras, 4, "p")
    f, f2 = more([x.strip(" *") for x in features], 12, "li")
    fold = lambda inner: '<details class="more"><summary>%s</summary>%s</details>' % (e(C.UI["read_more"]), inner)
    blocks = ""
    if fx and not features and sum(map(len, paras)) < 340:
        paras = []      # the three facts already say all of it
    if paras:
        blocks += '<section class="info"><h2>%s</h2><div class="prose">%s%s</div></section>' % (e(C.UI["details_heading"]), a, fold(a2) if a2 else "")
    if features:
        blocks += '<section class="info"><h2>%s</h2><div><ul class="feat">%s</ul>%s</div></section>' % (
            e(C.UI["spec_heading"]), f, fold('<ul class="feat">%s</ul>' % f2) if f2 else "")
    if faq:
        blocks += '<section class="info"><h2>%s</h2><div class="prose">%s</div></section>' % (e(C.UI["faq_heading"]), "".join("<p>%s</p>" % e(x) for x in faq))

    cats = set(b.CATS_OF.get(slug, []))
    pool = [s for s in (b.tax["brands"].get(br) or []) if s in b.PRODUCTS and s != slug]
    pool.sort(key=lambda s: not cats & set(b.CATS_OF.get(s, [])))
    related = ""
    if pool:
        head = '<div class="cat-head"><h2>%s <a href="/brands/%s/">%s</a></h2></div>' % (e(C.UI["related"]), e(br), e(b.brand_name(br)))
        related = '<section class="related"><div class="wrap">%s%s</div></section>' % (head, grid(b, pool[:4]))
    return """
<article class="hero%(pin)s"><div class="hero-in">
  %(crumb)s
  <p class="word" aria-hidden="true" style="--n:%(n).1f"><span>%(w1)s</span><span>%(w2)s</span></p>
  <div class="hero-shot">%(shot)s</div>
  <div class="hero-text">
    %(chip)s
    <h1>%(title)s</h1>
    <p class="lede">%(lede)s</p>
    <div class="tags">%(tags)s</div>
    <a class="btn btn-light" href="#quote">%(q)s</a>
  </div>
  %(facts)s
</div></article>
%(blocks)s
%(path)s
%(quote)s
%(related)s""" % {
        "pin": " pin" if fx else "", "crumb": crumb, "n": max(4, len(w) + 1.4 * len(re.findall("[WMm]", w))), "w1": e(w[:half]), "w2": e(w[half:]),
        "shot": shot(b, slug, lazy=False),
        "chip": '<a class="chip" href="/brands/%s/">%s</a>' % (e(br), e(b.brand_name(br))) if br else "",
        "title": e(p["title"]), "lede": e(lede), "tags": tags, "q": e(C.UI["quote_button"]),
        "facts": '<ul class="facts">%s</ul>' % "".join("<li>%s<span>%s</span></li>" % ("<b>%s</b>" % e(n) if n else "", e(t)) for n, t in fx) if fx else "",
        "blocks": '<div class="wrap infos">%s</div>' % blocks if blocks else "", "path": signal_path(b, slug), "quote": quote, "related": related}
