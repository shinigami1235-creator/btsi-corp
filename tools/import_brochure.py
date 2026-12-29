# -*- coding: utf-8 -*-
"""Adds the 2026 brochure's brands and products to data/, with their pictures.

Run once with the folder of images pulled from the PDF:
    python tools/import_brochure.py <image folder>
It writes new files only and never touches an existing product or brand.
"""
import glob, json, os, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = sys.argv[1]

def pic(n):
    return Image.open(glob.glob(os.path.join(SRC, "*_%s.png" % n))[0]).convert("RGBA")

def trim(im):
    box = im.getchannel("A").point(lambda a: 255 if a > 12 else 0).getbbox()
    return im.crop(box) if box else im

def canvas(ims, W, H, pad, zoom):
    """Lay one to three pictures side by side on white."""
    ims = [trim(i) for i in ims]
    out = Image.new("RGB", (W, H), "white")
    cell = (W - pad * (len(ims) + 1)) / len(ims)
    for k, im in enumerate(ims):
        s = min(cell / im.width, (H - 2 * pad) / im.height, zoom)
        im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
        x = round(pad + k * (cell + pad) + (cell - im.width) / 2)
        out.paste(im, (x, (H - im.height) // 2), im)
    return out

def dump(folder, slug, d):
    p = os.path.join(ROOT, "data", folder, slug + ".json")
    if os.path.exists(p):
        print("kept", folder, slug); return
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f, ensure_ascii=False, indent=2); f.write("\n")

BRANDS = {
 "teko": ("Teko Broadcast", "FM transmitters from 30W to 100kW", "Teko builds FM transmitters in Italy for stations of every size, from local community stations to national networks. The range has remote web control, modular power and several audio inputs.", 2462),
 "anywave": ("Anywave", "Digital TV transmitters, exciters and encoders", "Anywave is an Illinois company that designs and makes digital TV transmitters, exciters, encoders and signal processing systems for the ATSC, DVB-T/T2 and ISDB-T standards.", 2363),
 "psi": ("PSI", "FM and TV antennas and RF components", "PSI designs and makes antenna systems for FM radio and television, along with combiners, filters, transmission lines and other RF components.", 2294),
 "junger": ("Jünger Audio", "Voice and TV audio processors", "Jünger Audio was established in Berlin in 1990 and makes digital audio dynamics processors. More than 15,000 of its audio channels are on air worldwide.", 2769),
 "dnr": ("D&R Broadcast", "Analogue and hybrid broadcast consoles", "D&R Electronica was founded in Amsterdam in 1972 by Duco de Rijk and Ronnie Goene to build affordable audio mixing consoles. Its headquarters and factory are in Weesp, near Amsterdam.", 2318),
 "videoflow": ("VideoFlow", "Live video over IP networks", "VideoFlow carries broadcast video over any IP network, including the public internet. It adapts the bitrate as the line changes and runs in the cloud or on site.", 3093),
 "tsda": ("TSDA", "Telemetry and remote control for transmitter sites", "TSDA was founded in 2001 in Santa Rita do Sapucaí, Brazil. It makes monitoring and remote control systems for broadcast, telecom and industrial sites.", None),
 "eitv": ("EiTV", "Digital TV encoders and closed caption inserters", "EiTV is a Brazilian company that makes digital TV encoders, middleware, set-top boxes and platforms for OTT and IPTV.", 3377),
 "sunwood": ("Sunwood Acoustic", "Acoustic panels and soundproof booths", "Sunwood Acoustic has made custom acoustic products for more than ten years. It supplies wall panels for studios and offices and booths for calls and meetings.", 3445),
 "sumavision": ("Sumavision", "Digital video equipment", "Sumavision is one of the manufacturers in the 2026 8BTSI brochure. Ask us for its current models and prices.", 2329),
}
for slug, (name, line, blurb, img) in BRANDS.items():
    dump("brands", slug, {"name": name, "line": line, "blurb": blurb, "logo": ""})
    im = pic(img if img else 2339)
    canvas([im], 480, 240, 34, 3).save(os.path.join(ROOT, "assets/brands", slug + ".jpg"), quality=92)

# slug: title, brand, category, pictures, excerpt, extra paragraphs
P = {
 "teko-axon-30w": ("Teko Axon 30W FM Transmitter", "teko", "fm-transmitters", [2469], "Low power FM transmitter for community and local stations, with remote web control and several audio inputs.", ""),
 "teko-sensor-3000w": ("Teko Sensor 3000W FM Transmitter", "teko", "fm-transmitters", [2465], "Medium power FM transmitter in a rack chassis, with a separate exciter, remote web control and several audio inputs.", ""),
 "teko-cortex": ("Teko Cortex High Power FM Transmitters", "teko", "fm-transmitters", [2490], "Modular FM transmitters from 5kW to 100kW for wide area coverage.", "The amplifiers are modules, so power can be added and a unit can be serviced without replacing the transmitter.\n\nRemote control works through the web, SNMP, email and message alerts. Built-in redundancy keeps the station on air when a module fails."),
 "xda-touch": ("Continental Lensa X.DA Touch AM Transmitter", "continental-lensa", "am-transmitters", [2542], "Digital AM transmitter with a front panel touch screen for setup and monitoring.", "Protection circuits guard the transmitter against faults and the cabinet is built for difficult site conditions."),
 "anywave-magma": ("Anywave Magma Series TV Transmitter", "anywave", "tv-transmitters", [2567], "High power digital TV transmitters from 5kW to 12.5kW.", "Works with the ATSC, DVB-T/T2 and ISDB-T standards. Units arrive pre-tuned."),
 "anywave-granite": ("Anywave MHPTV Granite Series TV Transmitter", "anywave", "tv-transmitters", [2595], "Air cooled digital TV transmitter with a front panel touch screen.", ""),
 "anywave-flint": ("Anywave Flint Series Gap Filler", "anywave", "tv-transmitters", [2599], "Outdoor gap filler that brings digital TV to areas the main transmitter does not reach.", ""),
 "anywave-atsc": ("Anywave ATSC 3.0 and 1.0 Signal Chain", "anywave", "tv-exciters", [2592], "Exciters and modulators for a complete ATSC 3.0 or ATSC 1.0 signal chain.", ""),
 "aldena-asr-03-02-318": ("Aldena ASR.03.02.318 FM Antenna", "aldena", "radio-broadcast-antennas", [2624], "VHF Band II antenna for FM radio.", ""),
 "aldena-acf-02-02-218": ("Aldena ACF.02.02.218 FM Antenna", "aldena", "radio-broadcast-antennas", [2623], "VHF Band II antenna for FM radio.", ""),
 "aldena-atu-08-07-42x": ("Aldena ATU.08.07.42X UHF Panel", "aldena", "tv-broadcast-antennas", [2627, 2625], "UHF Band IV and V panel antenna for DVB-T.", ""),
 "emlab": ("Aldena EMLAB Antenna Software", "aldena", "antenna-software", [2663, 2669], "Software for designing antenna systems, planning coverage and checking environmental impact.", "EMLAB shows radiation patterns in 3D and maps coverage over terrain.\n\nThere are four versions. Base has the core calculation and antenna design tools. Evolution adds features for system planning. Coverage adds population coverage and network analysis. Multi-Coverage plans several networks and services together."),
 "psi-fmt": ("PSI FMT FM Antenna", "psi", "radio-broadcast-antennas", [2700], "FM broadcast antenna element for tower mounting.", ""),
 "psi-fm5clog": ("PSI FM5CLOG FM Antenna", "psi", "radio-broadcast-antennas", [2701], "Log periodic antenna for the FM band.", ""),
 "psi-fmy4": ("PSI FMY4 4 Element Yagi", "psi", "radio-broadcast-antennas", [2704], "Four element Yagi antenna for the FM band.", ""),
 "omnia-forza": ("Omnia Forza", "omnia", "audio-processors", [2804], "Omnia audio processing that runs as software and is controlled from a browser.", ""),
 "omnia-xii": ("Omnia XII", "omnia", "audio-processors", [2811], "Rack-mount broadcast audio processor with a front panel display and headphone output.", ""),
 "junger-dap4-vap": ("Jünger D*AP4 VAP Voice Processor", "junger", "microphone-processing", [2828], "Voice audio processor for microphones in radio and TV studios.", ""),
 "junger-aixpressor": ("Jünger AIXpressor TV Audio Processor", "junger", "tv-loudness-control", [2831], "Audio processor for television.", ""),
 "axia-quasar": ("Axia Quasar AoIP Mixing Console", "axia", "networked-radio-consoles", [2863], "Modular AoIP mixing console for on-air studios, on the Livewire+ and AES67 network.", ""),
 "axia-altus-se": ("Axia Altus SE Virtual Mixing Console", "axia", "networked-radio-consoles", [2866], "Virtual mixing console in a small desktop unit. The console runs in a web browser.", ""),
 "axia-pulsar": ("Axia Pulsar AoIP Mixing Console", "axia", "networked-radio-consoles", [2871], "Compact AoIP mixing console with motorised faders and a colour display.", ""),
 "intellimix-neo": ("Yellowtec Intellimix NEO", "yellowtec", "audio-mixers", [2891], "8-channel desktop mixer for studios and newsrooms, with touch control.", ""),
 "intellimix-pro": ("Yellowtec Intellimix PRO", "yellowtec", "audio-mixers", [2897], "8-channel desktop mixer with the full set of inputs and outputs and audio over IP.", ""),
 "intellimix-focus": ("Yellowtec Intellimix FOCUS", "yellowtec", "audio-mixers", [2896], "Compact 4-channel desktop mixer.", ""),
 "mika-desktop-mic-arm": ("Yellowtec m!ka Desktop Mic Arm", "yellowtec", "mic-arm", [3417], "Microphone arm that mounts to the studio desk.", ""),
 "dnr-airmate-8": ("D&R Airmate 8", "dnr", "audio-mixers", [2927], "8-channel analogue mixing console for radio studios.", ""),
 "dnr-webstation": ("D&R Webstation", "dnr", "audio-mixers", [2930], "Hybrid mixing console for small studios and web radio.", ""),
 "dnr-auron": ("D&R Auron", "dnr", "audio-mixers", [2933, 2934], "Hybrid mixing console with separate fader and master modules.", ""),
 "telos-infinity": ("Telos Infinity IP Intercom", "telos", "ip-intercom", [3001], "Intercom for broadcast and live production that runs on a standard IP network and needs no central matrix.", "Intercom and contribution audio share one network over VoIP and AoIP. There are no port limits, so panels and software stations can be added as the station grows."),
 "telos-infinity-beltpack": ("Telos Infinity Belt Pack and Headset", "telos", "ip-intercom", [3002, 3003], "Belt pack and single eared headset for crew on the Infinity intercom.", ""),
 "telos-infinity-dashboard": ("Telos Infinity Dashboard and Virtual Intercom", "telos", "ip-intercom", [3004, 2992], "Software for setting up the Infinity intercom and running intercom panels on a computer.", ""),
 "telos-vx-duo": ("Telos VX Duo", "telos", "broadcast-telephone-systems", [3025], "VoIP phone system for putting callers on air, in a small desktop unit.", "Works with AES67, Livewire and SIP, and is managed from a web browser."),
 "telos-vx-enterprise": ("Telos VX Enterprise", "telos", "broadcast-telephone-systems", [3028], "VoIP phone system for stations with several studios.", "Works with AES67, Livewire and SIP, and is managed from a web browser."),
 "telos-vxs": ("Telos VXs VoIP System", "telos", "broadcast-telephone-systems", [3033], "Virtual version of the Telos VX broadcast phone system.", "Works with AES67, Livewire and SIP, and is managed from a web browser."),
 "comrex-access-nx": ("Comrex ACCESS NX", "comrex", "audio-codecs", [3059], "Portable IP audio codec for remote broadcasts, shown with its mixer attached.", ""),
 "comrex-access-rack": ("Comrex ACCESS NX Rack", "comrex", "audio-codecs", [3068], "Rack-mount IP audio codec for the studio end of a remote link.", ""),
 "comrex-bric-link-iii": ("Comrex BRIC-Link III", "comrex", "audio-codecs", [3067], "Compact full-duplex IP audio codec for studio links.", ""),
 "videoflow-gateway": ("VideoFlow Video Gateway", "videoflow", "video-codecs", [3094], "Rack-mount gateway that sends live video over any IP network.", "The bitrate adapts as the line changes and lost data is recovered, so a station can use the public internet in place of a leased line."),
 "videoflow-compact-gateway": ("VideoFlow Compact Gateway", "videoflow", "video-codecs", [3095], "Small video gateway for one site or a remote broadcast.", ""),
 "winlogger": ("WinMedia winLogger", "winmedia", "radio-automation", [3135], "Broadcast logging, monitoring and compliance recording.", ""),
 "winsales": ("WinMedia winSales", "winmedia", "radio-automation", [7630, 7625], "Advertising sales, customer records and contracts for radio and TV stations.", "Spots are booked across several stations from any device. Approved quotes move into the winMedia Traffic module for playout, and invoices export to the station's accounting system."),
 "winai": ("WinMedia winAi", "winmedia", "radio-automation", [3175], "Writes scripts and makes voice segments for news, weather and other regular items.", "Works with winMedia and other systems. Finished audio and its metadata go to playout on a schedule."),
 "playbox-media-gateway": ("PlayBox Neo Media Gateway", "playbox", "tv-automation", [3254], "Routes content between SDI, NDI, IP and streaming.", ""),
 "playbox-ingest-recorder": ("PlayBox Neo Ingest and Compliance Recorder", "playbox", "tv-automation", [3256], "Captures and stores feeds for production and for compliance.", ""),
 "playbox-ts-time-delay": ("PlayBox Neo TS Time Delay", "playbox", "tv-automation", [3259], "Delays a transport stream for time-shifted broadcasting.", ""),
 "playbox-cloud2tv": ("PlayBox Neo Cloud2TV", "playbox", "tv-automation", [3227], "Runs TV channels from the cloud.", ""),
 "tsda-c-cube": ("TSDA C.Cube", "tsda", "remote-monitoring", [3321], "Digital TV signal analyser with its own antenna.", ""),
 "tsda-flex-lite": ("TSDA Flex Lite", "tsda", "remote-monitoring", [3322], "Rack-mount unit for monitoring and controlling a remote site.", ""),
 "tsda-snmp-hub": ("TSDA SNMP Hub", "tsda", "remote-monitoring", [3325], "Connects site equipment and sensors to a monitoring system over SNMP.", ""),
 "tsda-nemesys": ("TSDA Nemesys Remote Management Software", "tsda", "remote-monitoring", [3346], "Shows the state of equipment at every site and controls it from anywhere.", "Alarms arrive by email, SMS or API. Maps and dashboards show each site, and past readings can be compared with live ones."),
 "tsda-sensors": ("TSDA Site Sensors", "tsda", "remote-monitoring", [3350, 3349, 3352], "Temperature, current and level sensors for transmitter sites. They work with the Nemesys software.", ""),
 "eitv-lr-cc-inserter": ("EiTV LR CC Inserter", "eitv", "tv-encoders", [3380], "Subtitling unit that inserts closed captions.", ""),
 "eitv-isdbt-dual-encoder": ("EiTV ISDB-T Dual Encoder", "eitv", "tv-encoders", [3381], "Audio and video encoder for ISDB-T digital TV.", ""),
 "sunwood-cnc-pet-panel": ("Sunwood CNC Cut PET Acoustic Panel", "sunwood", "acoustic-panels", [3443], "PET wall panels cut to shape, including hexagons.", ""),
 "sunwood-grooved-panel": ("Sunwood Irregular Grooved Acoustic Panel", "sunwood", "acoustic-panels", [3449, 8201], "Grooved wall panels in wood and solid colours.", ""),
 "sunwood-silent-booth-s": ("Sunwood Silent Booth S", "sunwood", "acoustic-booths", [3464, 3463], "Small soundproof booth for one person, for calls and focused work.", ""),
 "sunwood-silent-booth-ml": ("Sunwood Silent Booth ML", "sunwood", "acoustic-booths", [3465], "Medium to large soundproof booth with facing seats and a table.", ""),
 "sunwood-silent-booth-pod": ("Sunwood Silent Booth Pod", "sunwood", "acoustic-booths", [3468], "Extra large soundproof pod for meetings.", ""),
}
for slug, (t, b, c, ims, ex, body) in P.items():
    dump("products", slug, {"title": t, "brand": b, "categories": [c], "photo": "", "excerpt": ex, "body": body})
    dst = os.path.join(ROOT, "assets/products", slug + ".jpg")
    if not os.path.exists(dst):
        canvas([pic(i) for i in ims], 960, 720, 60, 2).save(dst, quality=88)

PHOTOS = {"presenter": 2054, "mic-dark": 2118, "tower": 2142, "circuit": 2166, "engineers": 2167, "studio-mic": 2188,
          "solder": 2209, "console-flag": 5457, "mic-arms": 2251, "operator": 2263, "studio-desk": 3499}
for n, i in PHOTOS.items():
    im = pic(i).convert("RGB")
    if n == "circuit": im = im.crop((8, 8, im.width - 8, im.height - 8))
    im.thumbnail((1400, 1600), Image.LANCZOS)
    im.save(os.path.join(ROOT, "assets/photos", n + ".webp"), quality=84, method=6)
print(len(P), "products", len(BRANDS), "brands")
