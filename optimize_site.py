"""Generate display-only assets from public images; never modify storage originals."""
import hashlib, io, json, pathlib, re, sys, urllib.request, urllib.parse, html
from PIL import Image, ImageOps
from generate_sitemap import BASE, KEY, fetch, image_ok

def build(out):
    dest=out/'assets'/'optimized'; dest.mkdir(parents=True,exist_ok=True)
    mapping={}
    def optimize(src,cover=False):
        if not image_ok(src): return None
        if src in mapping:return mapping[src]
        try:
            with urllib.request.urlopen(src,timeout=20) as r: raw=r.read(15*1024*1024+1)
            if len(raw)>15*1024*1024:raise ValueError('image too large')
            with Image.open(io.BytesIO(raw)) as original:
                im=ImageOps.exif_transpose(original).convert('RGB'); w,h=im.size
                variants=[]
                widths=(640,960,1440,1920,2560,3840) if cover else (480,800,1400,2000)
                quality=90 if cover else 85
                for width in sorted(set(min(w,x) for x in widths)):
                    copy=im.copy();copy.thumbnail((width,round(h*width/w)),Image.Resampling.LANCZOS)
                    name=hashlib.sha256(raw).hexdigest()[:24]+f'-q{quality}-{width}.webp';copy.save(dest/name,'WEBP',quality=quality,method=4,**({'icc_profile': original.info['icc_profile']} if original.info.get('icc_profile') else {}))
                    variants.append([f'/assets/optimized/{name}',width])
                result={'width':w,'height':h,'src':variants[min(1,len(variants)-1)][0],'srcset':', '.join(f'{u} {n}w' for u,n in variants)};mapping[src]=result;return result
        except Exception as e: print('Display optimization skipped:',type(e).__name__);return None
    # Studio continues to own cover URLs. Generate only public display derivatives.
    # A new Studio upload is immediately usable even before the next scheduled build.
    try:
        req=urllib.request.Request(BASE+'/rest/v1/site_settings?select=content&id=eq.1',headers={'apikey':KEY})
        with urllib.request.urlopen(req,timeout=20) as response: rows=json.load(response)
        settings=(rows[0].get('content') or {}) if rows else {}
        for key in ('home_cover_desktop','home_cover_mobile'):
            optimize(settings.get(key),cover=True)
    except Exception as e: print('Cover optimization skipped:',type(e).__name__)
    bios=fetch('biography','id,title,content,image_url,sort_order');bios.sort(key=lambda r:r.get('sort_order') or 0)
    bio=next((r for r in bios if image_ok(r.get('image_url')) and r.get('content')),next((r for r in bios if r.get('content')),bios[0] if bios else {}))
    portrait=bio.get('image_url'); optimize(portrait)
    for r in fetch('photos','id,image_url,photo_metadata'):
        m=r.get('photo_metadata') or {}; src=r.get('image_url')
        thumb=m.get('gallery_url') if m.get('gallery_source')==src else None
        optimize(thumb if image_ok(thumb) else src)
    def tag(src,alt,sizes,lazy):
        m=mapping.get(src); e=lambda v:html.escape(str(v),quote=True)
        if not m:return None
        return f'<img src="{e(m["src"])}" srcset="{e(m["srcset"])}" sizes="{sizes}" width="{m["width"]}" height="{m["height"]}" data-source="{e(src)}" alt="{e(alt)}" decoding="async" loading="{"lazy" if lazy else "eager"}"'+('' if lazy else ' fetchpriority="high"')+'>'
    for name in ('index.html','about.html'):
        p=out/name;s=p.read_text();
        if t:=tag(portrait,'Portrait of Jubair Hosen Junet (জুবায়ের হোসেন জুনেট), photographer and cinematographer','(max-width: 700px) min(260px, 90vw), 310px' if name=='index.html' else '(max-width: 760px) 90vw, 40vw',True):
            s=re.sub(r'(<figure class="about-figure" id="portrait">)\s*<img[^>]*>',lambda m:m[1]+t,s,count=1)
        p.write_text(s)
    (out/'assets'/'optimized-map.js').write_text('window.JUNET_DISPLAY_IMAGES='+json.dumps(mapping,ensure_ascii=True).replace('<','\\u003c')+';')
    print('Optimized display sources:',len(mapping))
if __name__=='__main__':build(pathlib.Path(sys.argv[1]))
