# -*- coding: utf-8 -*-
"""The home page. build.py calls body(build) with itself, so the helpers and data come from there."""
import json
import os

import content as C


def body(b):
    e = b.e
    order = sorted(b.BRANDS, key=lambda x: b.BRANDS[x]["name"].lower())
    n_of = lambda d: len({x for c in d["categories"] for x in b.tax["categories"].get(c, [])})

    # ---- the scroll scene
    stops, steps, anchors = [], [], []
    for s in C.SCENE_STOPS:
        items = []
        for it in s["items"]:
            if len(it) == 2:
                slug, line = it
                items.append(
                    '<li class="hl"><a href="/products/%s/"><img src="%s" alt="" width="72" height="54" loading="lazy">'
                    '<span><b>%s</b>%s</span></a></li>'
                    % (e(slug), e(b.product_image(slug)), e(b.PRODUCTS[slug]["title"]), e(line)))
            else:
                items.append('<li class="hl hl-text"><a href="%s"><span><b>%s</b>%s</span></a></li>'
                             % (e(it[2]), e(it[0]), e(it[1])))
        stops.append("""
    <article class="chap" data-from="%s" data-to="%s">
      <img class="chap-photo" src="/assets/photos/%s.webp" alt="%s" loading="lazy" width="900" height="1200">
      <div class="chap-box">
        <h2>%s</h2>
        <p>%s</p>
        <ul>%s</ul>
      </div>
    </article>""" % (s["from"], s["to"], e(s["photo"]), e(s["alt"]), e(s["title"]), e(s["body"]), "".join(items)))
        anchors.append('<span class="stop" id="%s" style="top:%dvh"></span>' % (e(s["id"]), round((s["from"] + .32) * 100)))
        steps.append('<li><a href="#%s">%s</a></li>' % (e(s["id"]), e(s["nav"])))

    # ---- brands
    combs, facts = [], {}
    for i, k in enumerate(order):
        m = b.BRANDS[k]
        slugs = b.tax["brands"].get(k, [])
        pic = next((s for s in BRAND_PICK.get(k, []) + slugs if s in b.PRODUCTS and b.product_image(s)), None)
        facts[k] = [m["name"], m["line"], len(slugs), (b.BASE + b.product_image(pic)) if pic else "",
                    b.PRODUCTS[pic]["title"] if pic else ""]
        combs.append('<li style="--i:%d"><a class="hex" href="/brands/%s/" data-b="%s"><img src="%s" alt="%s" loading="lazy"></a></li>'
                     % (i, e(k), e(k), e(b.brand_logo(k)), e(m["name"])))
    first = "telos"
    f = facts[first]

    # ---- equipment groups
    rows, pics = [], []
    for i, (s, d) in enumerate(b.tax["pillars"].items()):
        pick = PILLAR_PICK[s]
        rows.append("""<li><a href="/equipment/%s/" data-g="%d"%s>
        <img src="%s" alt="" width="96" height="72" loading="lazy">
        <span><b>%s</b><small>%s</small></span><i>%d</i></a></li>"""
                    % (e(s), i, ' class="on"' if not i else "", e(b.product_image(pick)), e(d["title"]), e(C.PILLARS[s]["card"]), n_of(d)))
        pics.append('<img src="%s" alt="%s" width="900" height="675" loading="lazy"%s>'
                    % (e(b.product_image(pick)), e(b.PRODUCTS[pick]["title"]), ' class="on"' if not i else ""))

    # ---- services
    svc = "".join("""
      <li class="srv" data-n="%d">
        <img class="srv-photo" src="/assets/photos/%s.webp" alt="%s" loading="lazy" width="900" height="900">
        <h3><a href="/services/#%s">%s</a></h3>
        <p>%s</p>
        <p class="srv-points">%s</p>
      </li>""" % (i, e(s["photo"]), e(s["alt"]), e(s["id"]), e(s["title"]), e(s["body"]), e(", ".join(s["points"])))
                  for i, s in enumerate(C.SERVICES))
    svc_pics = "".join('<img src="/assets/photos/%s.webp" alt="" loading="lazy" width="900" height="900"%s>'
                       % (e(s["photo"]), ' class="on"' if not i else "") for i, s in enumerate(C.SERVICES))

    # ---- customers
    q = "".join("""
      <figure class="say%s" id="say-%d" role="tabpanel" aria-labelledby="who-%d"><blockquote>%s</blockquote></figure>"""
                % (" on" if not i else "", i, i, e(t["quote"])) for i, t in enumerate(b.TESTIMONIALS))
    who = "".join("""
      <button type="button" role="tab" id="who-%d" aria-controls="say-%d" aria-selected="%s"><b>%s</b><span>%s</span></button>"""
                  % (i, i, "false" if i else "true", e(t["name"]), e(t["role"])) for i, t in enumerate(b.TESTIMONIALS))

    em = "".join('<li><b>%s</b><span>%s</span></li>' % (e(a), e(t)) for a, t in C.HOME["emergency_steps"])
    co = C.COMPANY
    return """
<section class="air" data-model="%(base)s/assets/models/station.glb" aria-label="Signal path">
  %(anchors)s
  <div class="air-stage">
    <div class="air-canvas"><img class="air-poster" src="/assets/photos/mic-arms.webp" alt="" width="900" height="1200" fetchpriority="high"></div>
    <div class="air-word air-on" aria-hidden="true"><span>ON</span></div>
    <div class="air-word air-air" aria-hidden="true"><span>AIR</span></div>
    <div class="air-intro">
      <h1>%(h1)s</h1>
      <p>%(sub)s</p>
    </div>
    <div class="air-cta">
      <a class="btn btn-light" href="/contact/#quote">%(c1)s</a>
      <a class="btn btn-ghost" href="/equipment/">%(c2)s</a>
    </div>
    %(stops)s
    <div class="map-pin" aria-hidden="true"><span>8BTSI, Pasig City</span></div>
    <nav class="path" aria-label="Signal path"><ol>%(steps)s</ol></nav>
  </div>
</section>

<section class="sect brands" id="brands">
  <div class="wrap">
    <div class="sect-head"><h2>%(bh)s</h2><p>%(bs)s</p></div>
    <div class="comb-row">
      <ul class="comb r">%(combs)s</ul>
      <div class="comb-info" aria-live="polite">
        <img src="%(fimg)s" alt="%(ftitle)s" width="640" height="480" loading="lazy">
        <h3>%(fname)s</h3>
        <p>%(fline)s</p>
        <a class="link" href="/brands/%(first)s/">View %(fname)s products</a>
      </div>
    </div>
    <script type="application/json" id="brand-facts">%(facts)s</script>
  </div>
</section>

<section class="sect groups" id="equipment">
  <div class="wrap">
    <div class="sect-head"><h2>%(ph)s</h2><p>%(ps)s</p></div>
    <div class="groups-row">
      <ul class="group-list">%(rows)s</ul>
      <div class="group-pics" aria-hidden="true">%(pics)s</div>
    </div>
  </div>
</section>

<section class="storm" id="emergency">
  <div class="storm-stage">
    <canvas class="storm-wave" aria-hidden="true"></canvas>
    <div class="wrap storm-in">
      <div class="storm-head">
        <h2>%(eh)s</h2>
        <p>%(es)s</p>
        <a class="btn btn-light" href="tel:%(tel)s">Call %(phone)s</a>
      </div>
      <p class="storm-state" aria-hidden="true"><span>On air</span><span>Off air</span></p>
      <ol class="storm-steps">%(em)s</ol>
    </div>
  </div>
</section>

<section class="sect services" id="services">
  <div class="wrap">
    <div class="sect-head"><h2>%(sh)s</h2></div>
    <div class="srv-row">
      <div class="srv-pics" aria-hidden="true">%(svc_pics)s</div>
      <ul class="srv-list">%(svc)s
      </ul>
    </div>
  </div>
</section>

<section class="sect customers" id="customers">
  <div class="wrap">
    <h2>%(th)s</h2>
    <div class="say-row">
      <div class="say-who" role="tablist" aria-label="Customers">%(who)s
      </div>
      <div class="say-all">%(q)s
      </div>
    </div>
  </div>
</section>

<section class="closing">
  <div class="wrap closing-row">
    <div class="close-mark"><img src="/assets/site/logo-mark.png" alt="" width="160" height="160" loading="lazy"></div>
    <div class="closing-text">
      <h2>%(ch)s</h2>
      <p>%(cb)s</p>
      <a class="btn" href="/contact/#quote">%(c1)s</a>
      <ul class="closing-reach">
        <li><a href="tel:%(tel)s">%(phone)s</a></li>
        <li><a href="mailto:%(email)s">%(email)s</a></li>
      </ul>
    </div>
  </div>
</section>
""" % {
        "base": b.BASE, "anchors": "".join(anchors), "stops": "".join(stops), "steps": "".join(steps),
        "h1": e(C.HOME["h1"]), "sub": e(C.HOME["sub"]), "c1": e(C.HOME["cta_primary"]), "c2": e(C.HOME["cta_secondary"]),
        "bh": e(C.HOME["brands_h2"]), "bs": e(C.HOME["brands_sub"]), "combs": "".join(combs),
        "fimg": e(f[3][len(b.BASE):]), "ftitle": e(f[4]), "fname": e(f[0]), "fline": e(f[1]), "first": first,
        "facts": json.dumps(facts, ensure_ascii=False).replace("</", "<\\/"),
        "ph": e(C.HOME["pillars_h2"]),
        "ps": e(C.HOME["pillars_sub"] % {"products": len(b.PRODUCTS), "pillars": len(b.tax["pillars"])}),
        "rows": "".join(rows), "pics": "".join(pics),
        "eh": e(C.HOME["emergency_h2"]), "es": e(C.HOME["emergency_sub"]), "em": em,
        "tel": e(co["phone_link"]), "phone": e(co["phone_display"]), "email": e(co["email"]),
        "sh": e(C.HOME["services_h2"]), "svc": svc, "svc_pics": svc_pics,
        "th": e(C.HOME["testi_h2"]), "who": who, "q": q,
        "ch": e(C.HOME["close_h2"]), "cb": e(C.HOME["close_body"]),
    }


# The photograph that stands for each group and brand. Brands not listed use their first product.
PILLAR_PICK = {
    "rf-transmission": "teko-cortex", "tv-transmission": "anywave-atsc", "playout": "playbox-media-gateway",
    "studio-audio": "axia-quasar", "ip-codecs": "comrex-access-nx", "essentials": "mika-desktop-mic-arm",
    "acoustics": "sunwood-silent-booth-pod",
}
BRAND_PICK = {
    "telos": ["telos-vxs"], "omnia": ["omnia-xii"], "axia": ["axia-quasar"], "yellowtec": ["intellimix-pro"],
    "teko": ["teko-sensor-3000w"], "anywave": ["anywave-granite"], "aldena": ["aldena-acf-02-02-218"],
    "continental-lensa": ["xda-touch"], "playbox": ["playbox-media-gateway"], "winmedia": ["winlogger"],
    "sunwood": ["sunwood-silent-booth-pod"], "junger": ["junger-aixpressor"], "tsda": ["tsda-c-cube"],
}
