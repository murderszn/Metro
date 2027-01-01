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
assert f'{total} responses · {len(rows)} locations' in section
assert f'<!-- total -->{total}<!-- /total -->' in section
assert all(x not in section for x in ('<script','<iframe','<form','mailto:'))
assert section.count('class="malawi-detail"') == int('Lilongwe, Malawi' in rows)
assert ('separate detail of Malawi' in section) == ('Lilongwe, Malawi' in rows)
assert 'St. Louis area includes St. Louis, Missouri, and Columbia, Illinois.' in section
assert 'Columbia, Illinois' not in rows and 'St. Louis, Missouri' not in rows
assert 'The New York area includes New York City and Lake Grove on Long Island.' in section
assert not {'New York, New York','New York City, New York','Lake Grove, New York'} & rows.keys()
table = re.findall(r'<th scope="row">([^<]*)(?:<span>, ([^<]+)</span>)?</th><td>(\d+)</td>',section)
assert len(table)==len(rows) and {(f'{c}, {s}' if s else c):int(n) for c,s,n in table}==rows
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
    key = 'St. Louis area' if 'St. Louis area' in rows else next(iter(rows))
    rows[key]+=1
    (target/'respondents.json').write_text(json.dumps(rows))
    subprocess.run(run,check=True,stdout=subprocess.DEVNULL)
    assert f'<!-- total -->{total+1}<!-- /total -->' in (target/'index.html').read_text()
    rebuilt = (target/'index.html').read_text()
    assert f'{total+1} responses · {len(rows)} locations' in rebuilt
    if 'Lilongwe, Malawi' in rows and len(rows)>1:
        (target/'respondents.json').write_text(json.dumps({k:v for k,v in rows.items() if k!='Lilongwe, Malawi'}))
        subprocess.run(run,check=True,stdout=subprocess.DEVNULL)
        rebuilt=(target/'index.html').read_text()
        assert 'malawi-detail' not in rebuilt and 'separate detail of Malawi' not in rebuilt
    for separate in ('Columbia, Illinois','St. Louis, Missouri','New York, New York','New York City, New York','Lake Grove, New York'):
        (target/'respondents.json').write_text(json.dumps({**rows,separate:1}))
        assert subprocess.run(run,capture_output=True).returncode != 0
        assert (target/'index.html').read_text()==rebuilt
print('Passed: heading, counts, location labels, static table, marker separation and repeatable updates')
