"""Run with Python 3 from any directory after editing respondents.json."""
from pathlib import Path
from math import radians, sin, cos, sqrt
from html import escape
import json

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "index.html"
# Approximate city centers only. Values: latitude, longitude, horizontal label
# direction (1 = right), label vertical offset, use the two-city inset.
PLACES = {
    "St. Louis, Missouri": (38.6270, -90.1994, -1, 0, True),
    "Atlanta, Georgia": (33.7490, -84.3880, 1, 0, False),
    "Chicago, Illinois": (41.8781, -87.6298, -1, 0, False),
    "Cleveland, Ohio": (41.4993, -81.6944, -1, -58, False),
    "Columbia, Illinois": (38.4437, -90.2010, 1, 0, True),
    "Houston, Texas": (29.7604, -95.3698, 1, 67, False),
    "New York, New York": (40.7128, -74.0060, -1, 65, False),
    "Seattle, Washington": (47.6062, -122.3321, 1, 0, False),
}

def project(lat, lon):
    # Spherical Albers equal-area, standard parallels 29.5 and 45.5, center -96.
    n = 0.6028370046288244
    r = sqrt(1.351221325417899 - 2 * n * sin(radians(lat))) / n
    theta = radians(lon + 96) * n
    return (47 + 1254.9315826482468 * (r * sin(theta) + .3688896198013688),
            58 + 1254.9315826482468 * (r * cos(theta) - 1.0585335220282912))

def marker(city, count):
    lat, lon, direction, dy, inset = PLACES[city]
    x, y = project(lat, lon)
    if inset:
        x, y = 219 + (x - 608.25) * 26, 568 + (y - 339.2) * 26
    anchor = "start" if direction == 1 else "end"
    label = escape(city.split(",")[0])
    offset = 40 if not dy else -8
    guide = f'<path d="M0 0V{dy - (24 if dy > 0 else -24)}" stroke="#795106" stroke-width="2.5"/>' if dy else ""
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
        raise ValueError("Repeated city key. Combine spelling variants first.")
    return data

counts = json.loads((ROOT / "respondents.json").read_text(), object_pairs_hook=unique)
if not counts or any(k not in PLACES or type(v) is not int or v < 1 for k,v in counts.items()):
    raise ValueError("Use positive whole counts and cities listed in PLACES.")
total = sum(counts.values())
rows, markers = [], []
for city, count in sorted(counts.items(), key=lambda pair: (-pair[1], pair[0])):
    name, state = map(escape, city.split(", "))
    rows.append(f'<tr><th scope="row">{name}<span>, {state}</span></th><td>{count}</td></tr>')
    markers.append(marker(city, count))
source = PAGE.read_text()
for key, content in {"summary":f"{total} responses · {len(counts)} cities", "markers":"\n".join(markers),
                     "rows":"\n".join(rows), "total":str(total)}.items():
    source = replace(source, key, content)
PAGE.write_text(source)
print(f"{total} responses across {len(counts)} cities")
