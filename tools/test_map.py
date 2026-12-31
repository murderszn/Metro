"""Check the static map and table against respondents.json. No third-party packages."""
from pathlib import Path
import json
import re
import subprocess
import sys
import tempfile
from shutil import copyfile

root = Path(__file__).resolve().parents[1]
rows = json.loads((root/'respondents.json').read_text())
total = sum(rows.values())
page = (root/'index.html').read_text()
section = page.split('<section class="respondents"',1)[1].split('</section>',1)[0]
assert f'{total} responses · {len(rows)} cities' in section
assert f'<!-- total -->{total}<!-- /total -->' in section
assert all(x not in section for x in ('<script','<iframe','<form','mailto:'))
table = re.findall(r'<th scope="row">([^<]*)<span>, ([^<]+)</span></th><td>(\d+)</td>',section)
assert len(table)==len(rows) and {f'{c}, {s}':int(n) for c,s,n in table}==rows
labels = re.findall(r'class="city-name"[^>]*>([^<]+)<',section)
counts = re.findall(r'class="count"[^>]*>(\d+)<',section)
assert list(zip(labels,counts))==[(c,n) for c,s,n in table]
assert len(labels)==len(counts)==len(rows)
points = re.findall(r'<g transform="translate\(([\d.]+) ([\d.]+)\)">',section)
assert len(points)==len(rows)
for i,(x,y) in enumerate(points):
    for a,b in points[:i]:
        assert (float(x)-float(a))**2+(float(y)-float(b))**2 > 60**2, 'Overlapping markers'
with tempfile.TemporaryDirectory() as tmp:
    target=Path(tmp)
    (target/'tools').mkdir()
    for name in ('index.html','respondents.json','tools/update_map.py'):
        copyfile(root/name,target/name)
    run=[sys.executable,str(target/'tools/update_map.py')]
    subprocess.run(run,check=True)
    assert (target/'index.html').read_text()==page, 'Rebuild the snapshot before committing'
    rows[next(iter(rows))]+=1
    (target/'respondents.json').write_text(json.dumps(rows))
    subprocess.run(run,check=True,stdout=subprocess.DEVNULL)
    assert f'<!-- total -->{total+1}<!-- /total -->' in (target/'index.html').read_text()
print('Passed: heading, counts, city labels, static table, marker separation and repeatable updates')
