"""Build public, crawlable photo and district pages into the Pages artifact only."""
import json, urllib.request, urllib.parse, xml.etree.ElementTree as ET, uuid, pathlib, sys, re, html
BASE='https://puualzkivohhjtriociv.supabase.co'
KEY='sb_publishable_0xaSM-r1Tqo4VXFr6-A-gw_2cMk544Y'
SITE='https://jubairhosenjunet.github.io/'
NS='http://www.sitemaps.org/schemas/sitemap/0.9'; IMG='http://www.google.com/schemas/sitemap-image/1.1'
ET.register_namespace('',NS); ET.register_namespace('image',IMG)
def fetch(table,fields):
    rows=[]
    while True:
        q=urllib.parse.urlencode({'select':fields,'published':'eq.true','order':'id.asc','limit':500,'offset':len(rows)})
        req=urllib.request.Request(BASE+'/rest/v1/'+table+'?'+q,headers={'apikey':KEY})
        with urllib.request.urlopen(req,timeout=30) as r: batch=json.load(r)
        if not isinstance(batch,list): raise ValueError('Unexpected API response')
        rows.extend(batch)
        if len(batch)<500:return rows

def esc(v):return html.escape(str(v or ''),quote=True)
def js(v):return json.dumps(v,ensure_ascii=False).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
def image_ok(v):return isinstance(v,str) and v.startswith(BASE+'/storage/v1/object/public/junet-photos/')
DISTRICT_BN={'dinajpur':'দিনাজপুর','panchagarh':'পঞ্চগড়','sylhet':'সিলেট','moulvibazar':'মৌলভীবাজার','rangpur':'রংপুর'}
def slug(v):return re.sub(r'[^a-z0-9]+','-',v.lower()).strip('-')
def page(title,desc,canonical,body,schema,image=None):
    og=(f'<meta property="og:image" content="{esc(image)}"><meta property="og:image:alt" content="{esc(title)}"><meta name="twitter:image:alt" content="{esc(title)}"><meta name="twitter:image" content="{esc(image)}">' if image else '')
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)}</title><meta name="description" content="{esc(desc)}"><meta name="robots" content="index,follow,max-image-preview:large"><link rel="canonical" href="{esc(canonical)}"><meta property="og:type" content="website"><meta name="twitter:title" content="{esc(title)}"><meta name="twitter:description" content="{esc(desc)}"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{esc(canonical)}"><meta property="og:site_name" content="JUNET"><meta name="twitter:card" content="summary_large_image">{og}<link rel="icon" href="/favicon.png" type="image/png" sizes="96x96"><link rel="stylesheet" href="/assets/style.css"><script type="application/ld+json">{js(schema)}</script><style>body{{background:#151713;color:#f2f0e9;font-family:system-ui,sans-serif}}main{{max-width:1100px;margin:auto;padding:32px 20px}}main img{{max-width:100%;height:auto}}a{{color:inherit}}.seo-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:20px}}.seo-grid img{{width:100%;aspect-ratio:4/3;object-fit:cover}}nav{{display:flex;gap:20px;flex-wrap:wrap}}h1{{font-size:clamp(2rem,5vw,4rem)}} </style></head><body data-theme="dark"><main><nav aria-label="Navigation"><a href="/">JUNET.</a><a href="/index.html#archive">Archive</a><a href="/places.html">Places</a><a href="/about.html">About</a></nav>{body}<footer><p>© Jubair Hosen Junet. All rights reserved.</p></footer></main></body></html>'''
def generate(rows,locations,path):
    out=path.parent; loc={r['id']:r for r in locations}; root=ET.Element('{'+NS+'}urlset'); groups={}; links=[]
    def entry(u,image=None):
        e=ET.SubElement(root,'{'+NS+'}url'); ET.SubElement(e,'{'+NS+'}loc').text=u
        if image: ET.SubElement(ET.SubElement(e,'{'+IMG+'}image'),'{'+IMG+'}loc').text=image
    def write(rel,content):
        f=out/rel; f.parent.mkdir(parents=True,exist_ok=True); f.write_text(content,encoding='utf-8')
    for p in ('','places.html','films.html','publications.html','about.html','licensing.html','contact.html'):entry(SITE+p)
    for r in rows:
        ident=str(uuid.UUID(r['id'])); image=r.get('image_url');
        if not image_ok(image):continue
        title=r.get('title') or 'Photograph'; l=loc.get(r.get('location_id'),{}); district=l.get('district_name') or ''; place=l.get('name') or ''; ds=slug(district)
        desc=r.get('seo_description') or r.get('description') or f'{title} — photography by Jubair Hosen Junet'+(f' in {district}, Bangladesh.' if district else '.')
        alt=r.get('alt_text') or (title + (' — '+place if place else '') + (' — '+district if district and district!=place else '')); rel=f'photographs/{ident}/index.html'; canonical=SITE+f'photographs/{ident}/'; legacy=SITE+'?photo='+ident
        schema={'@context':'https://schema.org','@type':'ImageObject','name':title,'description':desc,'contentUrl':image,'url':canonical,'creator':{'@type':'Person','name':'Jubair Hosen Junet','@id':SITE+'#person'},'creditText':'Jubair Hosen Junet','copyrightNotice':'© Jubair Hosen Junet. All rights reserved.','@id':canonical+'#image','representativeOfPage':True}
        schema['license']=SITE+'licensing.html'; metadata=r.get('photo_metadata') or {}
        if isinstance(metadata,dict) and re.fullmatch(r'\d{4}-\d{2}-\d{2}',str(metadata.get('captured',''))):schema['dateCreated']=metadata['captured']
        if place:schema['contentLocation']={'@type':'Place','name':place}
        schema={'@context':'https://schema.org','@graph':[schema,{'@type':'WebPage','@id':canonical+'#page','url':canonical,'name':title,'description':desc,'primaryImageOfPage':{'@id':canonical+'#image'},'isPartOf':{'@id':SITE+'#website'}},{'@type':'Person','@id':SITE+'#person','name':'Jubair Hosen Junet','alternateName':['Junet','Jubair Hosen','জুবায়ের হোসেন জুনেট','জুনেট'],'url':SITE+'about.html'},{'@type':'WebSite','@id':SITE+'#website','url':SITE,'name':'JUNET','alternateName':'JUNET Photography'}]}
        body=f'<article><h1>{esc(title)}</h1><p>Photography by <a href="/about.html">Jubair Hosen Junet</a></p><figure><img src="{esc(image)}" alt="{esc(alt)}" decoding="async" fetchpriority="high"><figcaption>{esc(place)}</figcaption></figure><p>{esc(r.get("description") or desc)}</p><p><a href="{esc(legacy)}">Open interactive photograph · editions &amp; photo information</a></p></article>'
        if ds:body+=f'<p><a href="/districts/{ds}/">Explore {esc(district)} photography</a></p>';groups.setdefault(ds,(district,[]))[1].append((canonical,title,image,alt))
        write(rel,page(r.get('seo_title') or title+' | JUNET',desc,canonical,body,schema,image));entry(canonical,image);links.append((canonical,title))
    for ds,(district,items) in sorted(groups.items()):
        canonical=SITE+f'districts/{ds}/'; title=f'{district} Photography | JUNET'; desc=f'Explore published photographs from {district}, Bangladesh, by Jubair Hosen Junet.'
        bn=DISTRICT_BN.get(ds,''); bilingual=f'<p lang="bn">{esc(bn)} জেলার আলোকচিত্র — জুবায়ের হোসেন জুনেট।</p>' if bn else ''
        body=f'<h1>{esc(district)} photography</h1><p>{esc(desc)}</p>{bilingual}<div class="seo-grid">'+''.join(f'<article><a href="{esc(u)}"><img loading="lazy" decoding="async" src="{esc(im)}" alt="{esc(a)}"><h2>{esc(t)}</h2></a></article>' for u,t,im,a in items)+'</div>'
        write(f'districts/{ds}/index.html',page(title,desc,canonical,body,{'@context':'https://schema.org','@type':'CollectionPage','name':title,'url':canonical,'description':desc,'about':{'@type':'Place','name':district+', Bangladesh'},'mainEntity':{'@type':'ItemList','itemListElement':[{'@type':'ListItem','position':i,'url':u,'name':t} for i,(u,t,im,a) in enumerate(items,1)]}}));entry(canonical)
    canonical=SITE+'discover/'; body='<h1>Discover the photographic archive</h1><h2>Districts</h2><ul>'+''.join(f'<li><a href="/districts/{ds}/">{esc(d)}</a></li>' for ds,(d,_) in sorted(groups.items()))+'</ul><h2>Photographs</h2><ul>'+''.join(f'<li><a href="{esc(u)}">{esc(t)}</a></li>' for u,t in links)+'</ul>'
    write('discover/index.html',page('Photography archive | JUNET','Browse published photographs and district collections.',canonical,body,{'@context':'https://schema.org','@type':'CollectionPage','url':canonical}));entry(canonical)
    # Add crawlable archive link without replacing the existing gallery or scripts.
    for name in ('index.html','places.html'):
        f=out/name
        if f.exists():
            s=f.read_text(encoding='utf-8'); marker='<p><a href="/discover/">Browse the photographic index</a></p>'
            if marker not in s:s=s.replace('</footer>',marker+'</footer>',1);f.write_text(s,encoding='utf-8')
    ET.indent(root);ET.ElementTree(root).write(path,encoding='utf-8',xml_declaration=True)
    # Independent page-only sitemap for diagnosing image sitemap processing.
    plain=ET.Element('{'+NS+'}urlset')
    for item in root:
        e=ET.SubElement(plain,'{'+NS+'}url')
        ET.SubElement(e,'{'+NS+'}loc').text=item.find('{'+NS+'}loc').text
    ET.indent(plain);ET.ElementTree(plain).write(out/'sitemap-pages.xml',encoding='utf-8',xml_declaration=True)
    # Generate plain-text sitemap
    urls = [item.find('{'+NS+'}loc').text for item in root]
    (out/'sitemap.txt').write_text('\n'.join(urls)+'\n', encoding='utf-8')
    print(f'Generated {len(links)} photo pages and {len(groups)} district pages')
if __name__=='__main__':generate(fetch('photos','id,title,description,image_url,alt_text,location_id,seo_title,seo_description,photo_metadata'),fetch('locations','id,name,district_name'),pathlib.Path(sys.argv[1] if len(sys.argv)>1 else 'sitemap.xml'))
