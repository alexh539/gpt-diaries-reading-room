from lxml import html as H
from pathlib import Path
import zipfile,hashlib,json
d=Path('dist')
missing=set()
for f in d.rglob('*.html'):
 a=H.fromstring(f.read_text())
 for u in a.xpath('//@href|//@src'):
  if u.startswith('/'):
   p=d/u[1:].split('#')[0]
   if not p.exists() and not p.with_suffix('.html').exists():missing.add(u)
print('missing',len(missing),sorted(missing)[:10])
for f in d.rglob('*.docx'):assert zipfile.ZipFile(f).testzip()==None
m=json.load(open('manifest.json'))
for p,h in m.items():
 if not p.endswith('.html') and not p.startswith(('__grok','downloads/')) and p!='sitemap.xml':assert hashlib.sha256((d/p).read_bytes()).hexdigest()==h
print(len(m),len(list(d.rglob('*.html'))),len(list(d.rglob('*.docx'))))
assert not missing
import re
for f in d.rglob('*.html'):
 for s in H.fromstring(f.read_text()).xpath('//@srcset'):
  for u in s.split(','):assert (d/u.split()[0].lstrip('/')).is_file(),u
for f in d.glob('*/*.html'):
 new=H.fromstring(f.read_text())
 original=H.fromstring((Path('/workspace/GPT-Diaries/private/live')/f.relative_to(d)).read_text())
 assert not new.xpath('//a[contains(@href,".docx")]')
 assert new.xpath('//h1')[0].text_content()==original.xpath('//h1')[0].text_content()
 assert [e.text_content() for e in new.xpath('//*[starts-with(@id,"p-")]')]==[e.text_content() for e in original.xpath('//*[starts-with(@id,"p-")]')],f

assert not list(d.rglob('*.docx'))
for path in d.rglob('*'):
 assert path.suffix.lower() not in {'.docx','.zip','.doc'}
 if path.suffix in ('.html','.xml'):assert '.docx' not in path.read_text(),path
