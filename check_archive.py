from pathlib import Path
from lxml import html,etree
import json
pages={('/' if f.name=='index.html' else '/'+str(f.relative_to('dist').with_suffix(''))):html.fromstring(f.read_text()) for f in Path('dist').rglob('*.html')}
arc=pages['/archive']
rows=arc.xpath('//a[@class="row"]')
assert len(rows)==68 and all(x.findtext('small') for x in rows)
assert {x.get('href') for x in rows}=={p for p in pages if p.count('/')==2}
assert len(arc.xpath('//section[@id="nov10"]//a'))==7
for u,a in pages.items():
 nav=a.xpath('//header/nav/a/@href')
 assert '/archive' in nav and not {'/letters','/reports'}.intersection(nav)
 assert a.xpath('//meta[@name="robots"]/@content')==['noindex,nofollow']
 if u.startswith(('/letters','/reports')):assert a.xpath('//nav[@class="crumbs"]/a[@href="/archive"]')
 for href in a.xpath('//a[starts-with(@href,"/archive#")]/@href'):
  assert arc.get_element_by_id(href.split('#')[1]) is not None
assert json.loads(pages['/'].xpath('//script[@type="application/ld+json"]/text()')[0])['name']=='GPT Diaries'
assert len(etree.parse('dist/sitemap.xml').xpath('//*[local-name()="loc" and text()="https://gpt-diaries.blog/archive"]'))==1
print('Archive, breadcrumbs, staging directives and sitemap passed')
