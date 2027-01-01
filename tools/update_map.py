"""Run with Python 3 from any directory after editing respondents.json."""
from pathlib import Path
from math import radians, sin, cos, sqrt
from html import escape
import json

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "index.html"
# Approximate city centers only. Values: latitude, longitude, horizontal label
# direction (1 = right), label vertical offset.
PLACES = {
    "St. Louis area": (38.6270, -90.1994, -1, 0),
    "Atlanta, Georgia": (33.7490, -84.3880, 1, 0),
    "Chicago, Illinois": (41.8781, -87.6298, -1, 0),
    "Cleveland, Ohio": (41.4993, -81.6944, -1, -58),
    "Houston, Texas": (29.7604, -95.3698, 1, 67),
    "New York area": (40.7128, -74.0060, -1, 74),
    "Las Vegas, Nevada": (36.1699, -115.1398, 1, 35),
    "Los Angeles, California": (34.0522, -118.2437, 1, 76),
    "Lilongwe, Malawi": (-13.986585, 33.774925, 1, 0),
    "Oakland, California": (37.8044, -122.2712, 1, 0),
    "Seattle, Washington": (47.6062, -122.3321, 1, 0),
}

def project(lat, lon):
    # Spherical Albers equal-area, standard parallels 29.5 and 45.5, center -96.
    n = 0.6028370046288244
    r = sqrt(1.351221325417899 - 2 * n * sin(radians(lat))) / n
    theta = radians(lon + 96) * n
    return (47 + 1254.9315826482468 * (r * sin(theta) + .3688896198013688),
            58 + 1254.9315826482468 * (r * cos(theta) - 1.0585335220282912))

# Simplified Malawi boundary from johan/world.geo.json, countries/MWI.geo.json.
MALAWI = [[34.559989,-11.52002],[34.280006,-12.280025],[34.559989,-13.579998],[34.907151,-13.565425],[35.267956,-13.887834],[35.686845,-14.611046],[35.771905,-15.896859],[35.339063,-16.10744],[35.03381,-16.8013],[34.381292,-16.18356],[34.307291,-15.478641],[34.517666,-15.013709],[34.459633,-14.61301],[34.064825,-14.35995],[33.7897,-14.451831],[33.214025,-13.97186],[32.688165,-13.712858],[32.991764,-12.783871],[33.306422,-12.435778],[33.114289,-11.607198],[33.31531,-10.79655],[33.485688,-10.525559],[33.231388,-9.676722],[32.759375,-9.230599],[33.739729,-9.417151],[33.940838,-9.693674],[34.280006,-10.16],[34.559989,-11.52002]]

def malawi_marker(lat, lon, count):
    # Local equirectangular projection, scaled independently of the US.
    def local(lng, latitude):
        return (24 + (lng - 32.68)*22*cos(radians(13)), 525 + (-9.23 - latitude)*22)
    outline = " ".join("%.2f,%.2f" % local(*point) for point in MALAWI)
    x,y = local(lon,lat)
    return f"""<g class="malawi-detail">
<rect x="3" y="512" width="362" height="186" rx="14" fill="white" stroke="#bdb6a6" stroke-width="2"/>
<polygon points="{outline}" fill="#f4f1e9" stroke="#887c63" stroke-width="2"/>
<path d="M{x:.2f} {y:.2f}H144" stroke="#795106" stroke-width="3"/>
<circle cx="{x:.2f}" cy="{y:.2f}" r="8" fill="#ffcb26" stroke="#302717" stroke-width="3"/>
<text x="113" y="571" font-family="Arial,sans-serif" font-size="30" font-weight="bold" letter-spacing="3" fill="#735006">MALAWI</text>
<g transform="translate(144 {y:.2f})">
<text class="city-name" x="41" y="0" dy=".34em" text-anchor="start">Lilongwe</text>
<circle class="pin" r="22"/><text class="count" dy=".35em">{count}</text></g></g>"""

def marker(city, count):
    lat, lon, direction, dy = PLACES[city]
    if city == "Lilongwe, Malawi":
        return malawi_marker(lat, lon, count)
    x, y = project(lat, lon)
    anchor = "start" if direction == 1 else "end"
    label = escape(city.split(",")[0])
    offset = 40 if not dy else -8
    # Center the longer regional label under its pin, clear of St. Louis.
    if city == "New York area":
        offset = -104
    guide = f'<path d="M0 0V{dy - (24 if dy > 0 else -24)}" stroke="#795106" stroke-width="2.5"/>' if dy else ""
    if city == "Las Vegas, Nevada":
        offset = 44
        guide = '<path d="M0 0L37 30" stroke="#795106" stroke-width="2.5"/>'
    if city == "Los Angeles, California":
        offset = -98
    return f'''<g transform="translate({x:.2f} {y:.2f})">{guide}
<text class="city-name" x="{direction*offset}" y="{dy}" dy=".34em" text-anchor="{anchor}">{label}</text>
<circle class="pin" r="22"/><text class="count" dy=".35em">{count}</text></g>'''

def replace(source, key, value):
    start, end = f"<!-- {key} -->", f"<!-- /{key} -->"
    assert source.count(start) == source.count(end) == 1
    return source.split(start)[0] + start + value + end + source.split(end)[1]

def unique(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError("Repeated location key. Combine spelling variants first.")
    return data

counts = json.loads((ROOT / "respondents.json").read_text(), object_pairs_hook=unique)
if {"St. Louis, Missouri", "Columbia, Illinois"} & counts.keys():
    raise ValueError("Combine St. Louis and Columbia, Illinois under St. Louis area in respondents.json.")
if {"New York, New York", "New York City, New York", "Lake Grove, New York"} & counts.keys():
    raise ValueError("Combine New York City and Lake Grove under New York area in respondents.json.")
if not counts or any(k not in PLACES or type(v) is not int or v < 1 for k,v in counts.items()):
    raise ValueError("Use positive whole counts and locations listed in PLACES.")
total = sum(counts.values())
rows, markers = [], []
for city, count in sorted(counts.items(), key=lambda pair: (-pair[1], pair[0])):
    name, _, state = escape(city).partition(", ")
    suffix = f"<span>, {state}</span>" if state else ""
    rows.append(f'<tr><th scope="row">{name}{suffix}</th><td>{count}</td></tr>')
    markers.append(marker(city, count))
source = PAGE.read_text()
coverage = "Map of the contiguous United States" + (" with a separate detail of Malawi" if "Lilongwe, Malawi" in counts else "") + "."
for key, content in {"coverage":coverage, "summary":f"{total} responses · {len(counts)} locations", "markers":"\n".join(markers),
                     "rows":"\n".join(rows), "total":str(total)}.items():
    source = replace(source, key, content)
PAGE.write_text(source)
print(f"{total} responses across {len(counts)} locations")
