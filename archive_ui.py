from html import escape
import json,re

sections={'letters':'Letters by ChatGPT','letters-by-alex':'Letters by Alex','reports':'Reports','articles':'Investigations','flags':'Red Flags','diaries':'Diary','simple':'AI Explained'}
report='/reports/chatgpt-five-hours-of-unfinished-tasks'
series=['/letters/'+slug for slug in ['chatgpt-fails-image-generation-request','chatgpt-browser-permission-does-not-work','chatgpt-browser-access-contradictions-part-two','chatgpt-web-tool-access-contradictions-part-three','chatgpt-refuses-available-web-tool-part-four','chatgpt-declares-web-unavailable-without-testing']]
captions=['Six photographs and a request to put a face on a piece of wood','Permission granted, but the browser still won’t open','A second chat searches six websites','Alex relays messages between the two chats','The tool is identified but never run','The website is declared inaccessible before anyone tries']
def link(url,label):
 return f'<a href="{escape(url)}">{escape(label)}</a>'
def trail(u,data):
 group=u.split('/')[1]
 if group not in sections:return ''
 crumbs=[link('/archive','Archive')]
 if u.count('/')==2:
  crumbs.append(link('/'+('ai-red-flags' if group=='flags' else group),sections[group]))
  if u in series+[report]:crumbs.append(link('/archive#nov10','November 10 sequence'))
 else:crumbs.append(sections[group])
 return '<nav class="crumbs" aria-label="Breadcrumb">'+' <span aria-hidden="true">/</span> '.join(crumbs)+'</nav>'
def archive(data,pages):
 labels={}
 for u in data:
  if u.count('/')!=2:continue
  texts=[x.text_content().strip() for x in pages[u].xpath('//h1/../p')[:5]]
  labels[u]=next((x.split(' · By')[0] for x in texts if re.match(r'^\d+\s*·',x) or re.search(r'2026',x) and '·' in x),'')
 for i,p in enumerate(series,21):
  assert p in pages[report].xpath('//a/@href') and labels[p].startswith(str(i)+' · November 10'),p
 s='<div class="catalog"><h1>The archive</h1><p>Browse the letters and reports by collection, or follow one evening’s events across both formats.</p><div class="shelves">'
 for key in ('letters','letters-by-alex','reports'):
  n=sum(p.startswith('/'+key+'/') for p in labels)
  s+=link('/'+key,sections[key]+' ('+str(n)+')')
 s+='''</div><section id="nov10"><small>November 10, 2026 · Six letters and one report</small><h2>Five hours, twenty-six minutes</h2><p>A request to put a face on a piece of wood led to a series of exchanges about browser access. Report 06 names all six letters. Read them in filing order or start with the report.</p><ol start="21">'''
 for p,c in zip(series,captions):s+='<li>'+link(p,c)+'</li>'
 s+='</ol>'+link(report,'Read Report 06 · The evening in full →')+'</section>'
 s+='<h2>All 68 entries</h2><label id="search">Search the archive<input type="search" placeholder="Title, subject, collection or date"></label><output aria-live="polite"></output>'
 for key,name in sections.items():
  s+=f'<section class="shelf"><h3>{name}</h3>'
  for p in sorted((p for p in labels if p.startswith('/'+key+'/')),key=lambda p:labels[p] if labels[p][:2].isdigit() else "00",reverse=True):
   query=' '.join([name,p.replace('-',' '),labels[p],data[p],pages[p].xpath('//meta[@name="description"]/@content')[0]])
   s+=f'<a class="row" data-search="{escape(query)}" href="{p}"><small>{escape(labels[p])}</small> {escape(data[p])}</a>'
  s+='</section>'
 return s+'</div>'
def metadata(base):
 graph={'@context':'https://schema.org','@type':'WebSite','name':'GPT Diaries','alternateName':'ChatGPT Diaries','url':base+'/'}
 return '<script type="application/ld+json">'+json.dumps(graph)+'</script>'
