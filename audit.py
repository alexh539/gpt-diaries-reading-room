"""HTML and layout constraints only. Browser rendering is a separate check."""
from pathlib import Path
from lxml import html
import csv
out=Path('dist')
css=(out/'journal.css').read_text()
assert css.endswith(Path('extra.css').read_text())
assert css.count('{')==css.count('}')
assert 'grid-template-columns:repeat(3,minmax(0,1fr))' in css
assert '.story table{overflow-x:auto;' in css
rows=[]
for path in sorted(out.rglob('*.html')):
 doc=html.fromstring(path.read_text())
 def q(x):return doc.xpath('//'+x)
 assert len(q('h1'))==1 and len(q('header/nav/a'))==6,path
 assert q('meta[@name="viewport"]/@content')==['width=device-width,initial-scale=1']
 assert q('link[@rel="stylesheet"]/@href')==['/journal.css']
 assert not q('*[@style]'),path
 assert all(x.get('alt') is not None for x in q('img')),path
 entry=path.parent!=out
 if entry:
  assert len(q('div[@class="reading-tools"]//button'))>=2
  assert not q('a[contains(@href,".docx")]')
 assert not q('table[not(ancestor::div[contains(@class,"story")])] | //pre[not(ancestor::div[contains(@class,"story")])]'),path
 rows.append([str(path.relative_to(out)),len(q('img')),len(q('table')),len(q('pre')),len(q('button')),'pass','unverified'])
assert len(rows)==83
with open('/workspace/shared/downloads/responsive-checks.csv','w') as f:
 w=csv.writer(f)
 w.writerow(['Page','Images','Tables','Preformatted blocks','Buttons','Source checks','Rendered layout'])
 w.writerows(rows)
print(len(rows),'checked')
