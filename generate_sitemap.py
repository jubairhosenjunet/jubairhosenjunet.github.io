import json, urllib.request, urllib.parse, xml.etree.ElementTree as ET, uuid, pathlib, sys
BASE='https://puualzkivohhjtriociv.supabase.co'
KEY='sb_publishable_0xaSM-r1Tqo4VXFr6-A-gw_2cMk544Y'
SITE='https://jubairhosenjunet.github.io/'
NS='http://www.sitemaps.org/schemas/sitemap/0.9'; IMG='http://www.google.com/schemas/sitemap-image/1.1'
ET.register_namespace('',NS); ET.register_namespace('image',IMG)
def fetch():
    rows=[]
    while True:
        q=urllib.parse.urlencode({'select':'id,image_url','published':'eq.true','order':'id.asc','limit':500,'offset':len(rows)})
        req=urllib.request.Request(BASE+'/rest/v1/photos?'+q,headers={'apikey':KEY})
        with urllib.request.urlopen(req,timeout=30) as r: batch=json.load(r)
        if not isinstance(batch,list): raise ValueError('Unexpected API response')
        rows.extend(batch)
        if len(batch)<500: return rows

def generate(rows,path):
    root=ET.Element('{'+NS+'}urlset')
    def entry(loc,image=None):
        u=ET.SubElement(root,'{'+NS+'}url'); ET.SubElement(u,'{'+NS+'}loc').text=loc
        if image:
            i=ET.SubElement(u,'{'+IMG+'}image'); ET.SubElement(i,'{'+IMG+'}loc').text=image
    entry(SITE)
    for page in ("places.html", "films.html", "publications.html", "about.html", "licensing.html", "contact.html"):
        entry(SITE+page)
    for row in rows:
        ident=str(uuid.UUID(row['id'])); image=row.get('image_url') or ''
        if not image.startswith(BASE+'/storage/v1/object/public/junet-photos/'): continue
        entry(SITE+'?photo='+ident,image)
    ET.indent(root); ET.ElementTree(root).write(path,encoding='utf-8',xml_declaration=True)
if __name__=='__main__': generate(fetch(),pathlib.Path(sys.argv[1] if len(sys.argv)>1 else 'sitemap.xml'))
