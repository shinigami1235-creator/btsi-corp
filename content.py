# -*- coding: utf-8 -*-
"""Authored copy for the 8BTSI Corp site.

Everything in this file is written by hand and is checked by lint.py.
Product body text is not in here: it comes from catalogue.json and is the
manufacturer's own description, kept for factual accuracy.
"""

COMPANY = {
    "name": "8BTSI Corp.",
    "legal": "8BTSI Corp.",
    "tagline": "Being On-Air is Universal",
    "founded": "November 2006",
    "address_line1": "JEB Building, Unit 305",
    "address_line2": "Eulogio Amang Rodriguez Ave., Rosario",
    "address_line3": "Pasig City 1609, Metro Manila",
    "phone_display": "02 8700 3731",
    "phone_link": "+63287003731",
    "email": "info@btsi.com.ph",
    "support_email": "support@btsi.com.ph",
    "hours": "Weekdays, 8:30am to 5:30pm",
    "facebook": "https://www.facebook.com/8BTSI/",
    "linkedin": "https://www.linkedin.com/company/8btsi-corp/",
}

HOME = {
    "title": "8BTSI Corp. | Broadcast equipment and engineering, Philippines",
    "h1": "Broadcast equipment and engineering",
    "sub": (
        "8BTSI supplies, installs and services transmitters, antennas, consoles and "
        "playout systems for radio and TV stations across the Philippines."
    ),
    "cta_primary": "Request a quote",
    "cta_secondary": "View equipment",

    "brands_h2": "Brands we represent",
    "brands_sub": "Choose a brand to see its products.",

    "pillars_h2": "Equipment",
    "pillars_sub": "%(products)s products in %(pillars)s groups.",

    "emergency_h2": "24/7 emergency service",
    "emergency_sub": (
        "When a storm or a disaster takes a station off air, call us at any hour."
    ),
    "emergency_steps": [
        ("At once", "Engineers and equipment are sent to the transmitter site."),
        ("24 to 48 hours", "Site response for standard issues."),
        ("7 days", "Longest turnaround for severe structural damage."),
    ],

    "services_h2": "Services",
    "testi_h2": "Customers",

    "close_h2": "Being On-Air is Universal",
    "close_body": (
        "8BTSI Corp has served broadcasters in the Philippines since November 2006. "
        "Send us the power, coverage and studio you need and we will quote the "
        "equipment for it."
    ),

    "cta_h2": "Quotes and enquiries",
    "cta_body": (
        "Send us the power, coverage and studio you need and we will quote the "
        "equipment for it."
    ),
}

# The five stops of the scroll scene on the home page. "from" and "to" are
# counted in screens scrolled and match the camera stops in src/scene/main.js.
# An item is a product slug with one line, or a title, a line and an address.
SCENE_STOPS = [
    {
        "id": "studio", "nav": "Studio", "from": 0.95, "to": 2.08,
        "title": "Studio", "photo": "studio-mic", "alt": "Studio microphone behind a pop filter",
        "body": "Microphone arms, phone systems, intercom and wall panels for radio and TV studios.",
        "items": [
            ("mika-desktop-mic-arm", "Mounts to the studio desk"),
            ("telos-vxs", "Puts phone callers on air over IP"),
            ("sunwood-cnc-pet-panel", "Wall panels cut to shape, including hexagons"),
        ],
    },
    {
        "id": "console", "nav": "Console", "from": 2.3, "to": 3.45,
        "title": "Consoles", "photo": "console-flag", "alt": "Lit mixing console in a radio studio",
        "body": "On-air and production consoles that carry audio over the network.",
        "items": [
            ("axia-quasar", "Modular console for on-air studios"),
            ("axia-pulsar", "Compact console with motorised faders"),
            ("intellimix-pro", "8-channel desktop mixer"),
        ],
    },
    {
        "id": "transmitter", "nav": "Transmitter", "from": 3.88, "to": 5.02,
        "title": "Processing and transmitters", "photo": "circuit", "alt": "Transmitter circuit boards",
        "body": "Audio processors, FM, AM and digital TV transmitters.",
        "items": [
            ("omnia-xii", "Broadcast audio processor"),
            ("teko-cortex", "FM, 5kW to 100kW"),
            ("anywave-magma", "Digital TV, 5kW to 12.5kW"),
        ],
    },
    {
        "id": "antenna", "nav": "Antenna", "from": 5.5, "to": 6.62,
        "title": "Antennas", "photo": "tower", "alt": "Lattice broadcast tower against a blue sky",
        "body": "FM and TV antennas and the software to plan their coverage.",
        "items": [
            ("psi-fmt", "FM antenna element for tower mounting"),
            ("aldena-atu-08-07-42x", "UHF panel for digital TV"),
            ("emlab", "Antenna and coverage software"),
        ],
    },
    {
        "id": "nationwide", "nav": "Nationwide", "from": 7.05, "to": 8.6,
        "title": "Nationwide installation", "photo": "engineers", "alt": "Two 8BTSI engineers working inside an open transmitter cabinet",
        "body": "Our engineers plan, install and commission stations across the Philippines.",
        "items": [
            ("System design", "Frequency planning and transmission setup", "/services/#system-design"),
            ("Freight and permits", "Licensing, forwarding and delivery", "/services/#freight"),
            ("After sales", "Maintenance, repairs and online support", "/services/#after-sales"),
        ],
    },
]

# Each pillar: slug, title, short line for cards, longer intro for the page.
PILLARS = {
    "rf-transmission": {
        "title": "RF transmission",
        "card": "FM and AM transmitters, remote control units and radio antennas.",
        "intro": (
            "Radio transmission from a 20W community FM exciter up to a 100kW FM "
            "plant. We carry Elenos and Teko FM transmitters, Continental Lensa "
            "AM transmitters, the remote control and changeover units that keep an "
            "unattended site running, and Aldena and PSI antennas."
        ),
        "meta": (
            "FM and AM transmitters, remote control units, changeover systems and "
            "radio broadcast antennas supplied and installed in the Philippines by "
            "8BTSI Corp."
        ),
    },
    "tv-transmission": {
        "title": "TV transmission",
        "card": "Television transmitters, exciters, headend and loudness control.",
        "intro": (
            "Digital and analogue television transmission with Anywave and "
            "Teko transmitters, EiTV encoders, Linear Acoustic and "
            "Junger processors for loudness, and Aldena and PSI antennas for Band I, "
            "Band III and UHF."
        ),
        "meta": (
            "DVB-T television transmitters, exciters, satellite headend and DTV "
            "loudness control supplied and installed in the Philippines by 8BTSI Corp."
        ),
    },
    "playout": {
        "title": "Playout systems",
        "card": "Television and radio automation, ingest, graphics and ad insertion.",
        "intro": (
            "Automation that runs a channel without someone watching the clock. "
            "PlayBox covers television playout, ingest, on-screen graphics, ad "
            "insertion and archive, while WinMedia handles radio playout, music "
            "scheduling and traffic."
        ),
        "meta": (
            "PlayBox television automation and WinMedia radio automation for playout, "
            "ingest, graphics, ad insertion and scheduling, supplied in the "
            "Philippines by 8BTSI Corp."
        ),
    },
    "studio-audio": {
        "title": "Studio and audio",
        "card": "AoIP consoles, processing, routing, phone systems and intercom.",
        "intro": (
            "A studio built on audio over IP. Axia consoles and xNodes carry the audio "
            "on the network, Omnia processors shape what goes to the transmitter, "
            "Telos systems put callers on air, D&R and Yellowtec make the "
            "smaller mixers and Telos Infinity is the intercom."
        ),
        "meta": (
            "Axia AoIP mixing consoles, Omnia audio processing, Telos talkshow "
            "systems, routing, mixers and intercom from 8BTSI Corp "
            "in the Philippines."
        ),
    },
    "ip-codecs": {
        "title": "IP codecs",
        "card": "Audio and video codecs for remotes and studio to transmitter links.",
        "intro": (
            "Links that bring audio and video back from the field over whatever "
            "network is available. Telos codecs cover ISDN, IP and streaming links "
            "between studio and transmitter, Comrex sends audio and video from the "
            "field and VideoFlow carries live video over IP networks."
        ),
        "meta": (
            "Telos and Comrex audio and video IP codecs for remote broadcasts and "
            "studio to transmitter links, supplied in the Philippines by 8BTSI Corp."
        ),
    },
    "essentials": {
        "title": "Broadcast essentials",
        "card": "Remote monitoring, TV encoders, microphone arms and signal lamps.",
        "intro": (
            "The equipment around the main chain. TSDA reports on unattended "
            "transmitter sites, EiTV encodes digital TV and inserts captions, and "
            "Yellowtec makes the microphone arms and the signal lamps."
        ),
        "meta": (
            "Remote monitoring, digital TV encoders, microphone arms and signalling "
            "lamps for broadcast stations, supplied in the Philippines by 8BTSI Corp."
        ),
    },
    "acoustics": {
        "title": "Acoustics",
        "card": "Wall panels and soundproof booths for studios and offices.",
        "intro": (
            "Sunwood panels treat the walls and ceiling of a studio. "
            "Sunwood booths give one person or a small meeting a quiet room without "
            "building one."
        ),
        "meta": (
            "Acoustic wall panels and soundproof booths for studios and offices, "
            "supplied in the Philippines by 8BTSI Corp."
        ),
    },
}

CATEGORY_TITLES = {
    "fm-transmitters": "FM transmitters",
    "fm-remote-control-unit": "FM remote control and changeover",
    "am-transmitters": "AM transmitters",
    "radio-broadcast-antennas": "Radio broadcast antennas",
    "antenna-software": "Antenna software",
    "ip-intercom": "IP intercom",
    "remote-monitoring": "Remote monitoring",
    "tv-encoders": "TV encoders",
    "acoustic-booths": "Acoustic booths",
    "tv-transmitters": "TV transmitters",
    "tv-exciters": "TV exciters",
    "tv-headend": "TV headend",
    "tv-loudness-control": "TV loudness control",
    "tv-broadcast-antennas": "TV broadcast antennas",
    "tv-automation": "TV automation",
    "radio-automation": "Radio automation",
    "acoustic-panels": "Acoustic panels",
    "audio-interfaces-routing-control": "Audio interfaces, routing and control",
    "audio-mixers": "Audio mixers",
    "audio-processors": "Audio processors",
    "axia-software": "Axia software",
    "broadcast-telephone-systems": "Broadcast telephone systems",
    "mic-arm": "Microphone arms",
    "microphone-processing": "Microphone processing",
    "networked-radio-consoles": "Networked radio consoles",
    "signaling-device": "Signalling devices",
    "streaming-audio-processing-encoding": "Streaming audio processing and encoding",
    "audio-codecs": "Audio codecs",
    "video-codecs": "Video codecs",
}

# The six services in the 2026 brochure.
SERVICES = [
    {
        "id": "antenna", "title": "Antenna infrastructure and engineering", "photo": "tower",
        "alt": "Lattice broadcast tower against a blue sky",
        "body": "We design, supply and install the tower antennas and the lines that feed them.",
        "points": ["Antenna supply", "Tower installation", "Coverage planning"],
    },
    {
        "id": "system-design", "title": "System design, deployment and commissioning", "photo": "console-flag",
        "alt": "Lit mixing console in a radio studio",
        "body": "We plan the station, set up the transmission chain and test it before handover.",
        "points": ["Signal testing", "Frequency planning", "Transmission setup"],
    },
    {
        "id": "after-sales", "title": "Project management and after sales support", "photo": "solder",
        "alt": "Engineer repairing a circuit board",
        "body": "One team runs the project and looks after the equipment once it is on air.",
        "points": ["Preventive maintenance", "Troubleshooting", "24/7 online support"],
    },
    {
        "id": "studio-design", "title": "Studio design and technical integration", "photo": "studio-desk",
        "alt": "Radio studio desk with a console, a screen and headphones",
        "body": "We lay out the studio, wire it and connect it to the rest of the station.",
        "points": ["Studio layout", "Technical integration", "Infrastructure planning"],
    },
    {
        "id": "emergency", "title": "24/7 broadcast emergency service", "photo": "engineers",
        "alt": "Two 8BTSI engineers working inside an open transmitter cabinet",
        "body": (
            "Engineers go to transmitter sites hit by disasters and severe weather, at "
            "any hour. Site response is within 24 to 48 hours for standard issues and "
            "severe structural damage takes 7 days at most."
        ),
        "points": ["Emergency equipment", "Spare parts", "On-site repair"],
    },
    {
        "id": "freight", "title": "Permits, freight and delivery", "photo": "circuit",
        "alt": "Transmitter circuit boards",
        "body": "We handle the permits and licences and bring the equipment to the station.",
        "points": ["Permits and licensing", "Equipment forwarding", "On-time delivery"],
    },
]

# {brands}, {products} and {pillars} are filled in from the data by build.py.
COMPANY_PAGE = {
    "h1": "Our company",
    "lead": "Broadcast equipment supplied, installed and supported in the Philippines.",
    "body": [
        "8BTSI Corp was established in November 2006 to serve the broadcast and "
        "telecom industry in the Philippines.",
        "The company is a team of sales executives and engineers with long experience "
        "in Philippine broadcast. We supply equipment from {brands} manufacturers and "
        "support it here with project management, system planning, installation and "
        "wiring, and product training.",
        "We aim to supply reliable equipment at a price a station can carry and to "
        "stay reachable after the installation is signed off.",
    ],
    "stats": [
        {"figure": "20", "label": "Years of service"},
        {"figure": "{brands}", "label": "Manufacturers represented"},
        {"figure": "{products}", "label": "Products in the catalogue"},
        {"figure": "24/7", "label": "Emergency service"},
    ],
}

CONTACT_PAGE = {
    "h1": "Contact us",
    "lead": "Tell us what you need and an engineer will answer.",
    "form_note": "We answer quote requests on weekdays within office hours.",
}

# User interface strings. Instructional register, one rule per line.
UI = {
    "quote_button": "Request a quote",
    "quote_heading": "Request a quote",
    "quote_intro": "Fill in the form and we will send a price and a lead time.",
    "quote_intro_direct": "Send the model and what the station needs and we will come back with a price and a lead time.",
    "find_label": "Find a product",
    "find_placeholder": "Model, brand or category",
    "find_none": "Nothing matches that.",
    "field_name": "Name",
    "field_company": "Company or station",
    "field_email": "Email",
    "field_phone": "Contact number",
    "field_product": "Product",
    "field_message": "Message",
    "field_required": "required",
    "submit": "Send request",
    "nav_products": "Equipment",
    "nav_brands": "Brands",
    "nav_services": "Services",
    "nav_company": "Company",
    "nav_customers": "Customers",
    "nav_contact": "Contact",
    "back_to": "Back to",
    "view_all": "View all",
    "products_in": "Products in",
    "related": "More from",
    "spec_heading": "Features",
    "faq_heading": "Manufacturer FAQ",
    "details_heading": "Details",
    "read_more": "Read more",
    "path_heading": "Where it sits in the station",
    "image_pending": "Photograph to follow",
    "notfound_h1": "Page not found",
    "notfound_body": "Use the equipment menu to find the product.",
    "thanks_h1": "Request received",
    "thanks_body": "We will reply to the email address you gave.",
}
