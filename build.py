import archive_ui as ui
from pathlib import Path
from lxml import html as H
import shutil,json,re,html,hashlib
project=Path('/workspace/GPT-Diaries')
source=project/'private/live'
out=Path('dist')
for path in source.iterdir():
 if path.name in ['downloads','__grok','articles','letters','diaries','simple','flags','letters-by-alex','reports'] or path.suffix=='.html':continue
 if path.is_dir():shutil.copytree(path,out/path.name,dirs_exist_ok=True)
 else:shutil.copyfile(path,out/path.name)
base='https://gpt-diaries.blog'
read=lambda f:H.fromstring(f.read_text())
home=read(project/'reader/Journal.html')
header=home.xpath('//header')[0]
nav=header.find('nav')
nav.clear()
groups=['articles','ai-red-flags','diaries','simple','archive','about']
for slug,name in zip(groups,['Investigations','Red Flags','Diary','AI Explained','Archive','About']):
 nav.append(H.fromstring(f'<a href="/{slug}">{name}</a>'))
for a in header.xpath('.//a[starts-with(@href,"#")]'):a.set('href','/' if a.get('href')=='#home' else '/archive')
dump=lambda e:H.tostring(e,encoding='unicode')
header.find('b/a').text='SEARCH ↗'
header.find('b/a').set('href','/archive#search')
shell=dump(header)
files={('/'+str(p.relative_to(source))[:-5] if p.name!='home.html' else '/'):p for p in source.rglob('*.html')}
pages={u:read(f) for u,f in files.items()}
assert len(pages)==82
data={u:a.xpath('//h1')[0].text_content() for u,a in pages.items()}
def save(u,title,desc,content):
 f=out/(u.strip('/') or 'index')
 f=f.with_suffix('.html')
 f.parent.mkdir(exist_ok=True,parents=True)
 if u=='/':
  title='GPT Diaries | ChatGPT Investigations and AI Reliability'
  desc='Explore documented ChatGPT failures, memory controls and AI reliability tests by Alex Hall. Follow real incidents through investigations, satirical letters and reports.'
 content=ui.trail(u,data)+content
 extra=ui.metadata(base) if u=='/' else ''
 title,desc=map(lambda v:html.escape(v,quote=True),(title,desc))
 f.write_text(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><meta name="robots" content="noindex,nofollow"><meta name="description" content="{desc}"><link rel="canonical" href="{base}{u}"><meta property="og:title" content="{title}"><meta property="og:image" content="{base}/og.jpg"><meta property="og:description" content="{desc}"><meta property="og:url" content="{base}{u}"><meta property="og:site_name" content="GPT Diaries"><meta property="og:type" content="{"article" if u.count("/")==2 else "website"}"><meta name="twitter:card" content="summary_large_image">{extra}<link rel="stylesheet" href="/journal.css"><link rel="icon" href="/favicon.svg"></head><body class="A"><main>{shell}{content}<footer><a href="/about">About</a><a href="/scope">Scope</a><a href="/contact">Contact</a><a href="/archive">Archive</a><a href="/mysteries">Mysteries</a><a href="/tokenizer-calculator">Tokenizer</a><a href="/website-seo-checklist">SEO checklist</a><a href="/feed.xml">RSS</a></footer></main><script type="module" src="/journal.js"></script></body></html>''')
(out/'downloads').mkdir(exist_ok=True)
for name in ['Website-Visibility-SEO-Complete-Checklist-2026.pdf','GPT-Diaries-AI-Mysteries.txt']:
 shutil.copyfile(source/'downloads'/name,out/'downloads'/name)
for u,a in pages.items():
 e=a.xpath('//h1')[0].getparent()
 for i,table in enumerate(e.xpath(".//table"),1):
  table.set("tabindex","0")
  if not table.get("aria-label") and not table.xpath("./caption"): table.set("aria-label",f"Table {i}")
 for x in e.xpath('.//script|.//style'):x.drop_tree()
 for x in e.xpath('.//a[@href]'):
  url=x.get('href')
  if url.startswith(base+'/'):x.set('href',url[len(base):])
 for x in e.xpath('.//a[contains(@href,".docx")]'):
  parent=x.getparent()
  if parent.tag in ['p','li'] and parent.text_content().strip()==x.text_content().strip():parent.drop_tree()
  else:x.drop_tree()
 for x in e.xpath('.//*[@id="tokenizer-calculator"]'):
  x.clear();x.set('class','counter');x.set('id','tokenizer-calculator')
  x.append(H.fromstring('<div><label>Tokenizer calculator<textarea>croissant</textarea></label><select aria-label="Encoding"><option value="r50k_base-C7dVAAIM">Example split · GPT-2</option><option value="o200k_base-B3H3cx_g">Newer split · o200k</option></select><p aria-live="polite"></p></div>'))
 for x in e.xpath('.//button'):
  t=x.text_content()
  if t.startswith(('Comments','Subscribe')):x.drop_tree()
  else:x.set('type','button')
 for x in e.xpath('.//section[h2]'):
  if x.find('h2').text_content().lower()=='topics discussed':
   x.tag='details';x.find('h2').tag='summary'
 if u=='/':
  front=home.get_element_by_id('screen')
  for x in front.xpath('.//a'):x.set('href','/'+x.get('href')[1:].replace('browse/','archive'))
  for x in front.xpath('.//aside'):x.attrib.pop('onclick',None)
  e.find('h1').drop_tree()
  front.xpath('.//a[@class="go"]')[0].text='Read the memory investigation →'
  front.xpath('.//div[@class="bar"]/span')[0].text='Explore GPT Diaries'
  front.xpath('.//div[@class="bar"]/a')[0].text='Letters & reports · Archive ↗'
  cards=front.xpath('.//aside')
  cards[0].find('small').text='Archive · November 10'
  event=cards[0].xpath('.//a')[0]
  event.set('href','/archive#nov10')
  event.text='Six letters, one report and five hours of unfinished work'
  intro='<p class="mission">GPT Diaries investigates ChatGPT memory, privacy and reliability through recorded conversations and real tasks. <a href="/scope">How we document incidents</a></p>'
  content=intro+dump(front)+'<div class="story"><details><summary>Publication guide and downloads</summary>'+dump(e)+'</details></div>'
 else:
  if u.count('/')==2:
   tools=H.fromstring('<div class="reading-tools" role="group" aria-label="Reading tools"><b>Reading tools</b></div>')
   for row in list(e):
    if row.xpath('./button') and row.xpath('./button[starts-with(.,"Read")]'):
     tools.append(row)
   content='<div class="story entry '+u.split('/')[1]+'">'+dump(e)+dump(tools)+'</div>'
  else:
   content='<div class="story '+u.split('/')[1]+'">'+dump(e)+'</div>'
 save(u,a.findtext('.//title'),a.xpath('//meta[@name="description"]')[0].get('content'),content)
save('/archive','ChatGPT Letters, Reports and Incident Archive | GPT Diaries','Follow documented incidents through satirical letters, reports and investigations. Browse the GPT Diaries archive by collection or search by topic and date.',ui.archive(data,pages))
site_map=out/'sitemap.xml'
site_map.write_text(site_map.read_text().replace('</urlset>','  <url><loc>'+base+'/archive</loc></url>\n</urlset>'))
(out/'journal.css').write_text(home.findtext('.//style')+Path('extra.css').read_text())
shutil.copyfile('journal.js',out/'journal.js')
Path('manifest.json').write_text(json.dumps({str(f.relative_to(source)):hashlib.sha256(f.read_bytes()).hexdigest() for f in source.rglob('*') if f.is_file()},indent=1))
shutil.copyfile('voice.mjs',out/'voice.mjs')
