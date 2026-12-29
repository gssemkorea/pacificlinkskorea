"""Create the common cover and card assets from the local PLK design sources.
The CSS cover is painted once by Chrome. Only the foil uses a raster underlay
on the card. The PLK shapes and stippled world map stay as vector elements.
"""
from pathlib import Path
from base64 import b64encode
from xml.etree import ElementTree as ET
import json, math
from shapely.geometry import shape, Point
from shapely.ops import unary_union
from shapely.prepared import prep
from playwright.sync_api import sync_playwright
from assemble import HERE, home
MEDIA=home.ROOT/'media'
QA=HERE/'qa'
QA.mkdir(exist_ok=True)

def render_surfaces(browser):
    a=browser.new_page(viewport={'width':1200,'height':630},device_scale_factor=2)
    a.set_content("""<!doctype html><meta charset="utf-8"><style>body{margin:0}
      .back{width:1200px;height:620px;background:
      linear-gradient(95deg,rgb(3,29,54) 1%,rgba(3,45,85,.97) 24%,rgba(3,57,103,.68) 49%,rgba(6,65,118,.09) 92%),
      linear-gradient(0deg,rgba(0,40,73,.42),transparent 51%),
      url("""+home.src('golf-korea-1200.webp')+""") 50% 52% / cover no-repeat}
      .metal{width:1000px;height:630px;box-sizing:border-box;
        background:linear-gradient(121deg,#57778c,#e1edf8 10%,#ffffff 14%,#879eac 27%,#314d63 34%,#ebf3f7 48%,#fff 49%,#576e82 62%,#b0cbd7 74%,#f8fcfc 81%,#7f93a9 95%,#c3d4de);padding:7px}
      .face{height:100%;border-radius:45px;position:relative;overflow:hidden;
        background:linear-gradient(121deg,#162e49 0%,#1a4064 9%,#244c70 14%,#102b4a 30%,#071b33 50%,#081833 68%,#15375a 91%,#0d233f 100%);
        box-shadow:inset 0 0 3px 2px #000a13,inset 0 0 22px #04102382}
      .face:before{content:'';position:absolute;inset:0;
        background:repeating-linear-gradient(0deg,#ffffff09 0,#ffffff09 1px,#050d1b0a 1px,#050d1b0a 2.2px),
                   linear-gradient(155deg,#d9efff14,transparent 45%,transparent 61%,#08386514 81%,#d9efff13)}
      .face:after{content:'';position:absolute;inset:11px;border-radius:35px;border:1.9px solid #abc1d487}
    </style><div class="back"></div><div class="metal"><div class="face"></div></div>""")
    a.locator('.back').screenshot(path=MEDIA/'plk-cover-srgb.jpg',quality=97,type='jpeg')
    panel=a.locator('.metal').screenshot(type='jpeg',quality=98)
    a.close()
    return b64encode(panel).decode()

def dotmap():
    # Natural Earth 1:110m physical land, public domain. Pacific-centred projection.
    geom=prep(unary_union([shape(s) for s in json.loads((HERE/'land.json').read_text('utf8'))]))
    def xy(x,y):
        lon=((x-500)/2.69+153+180)%360-180
        lat=(320-y)/3.42
        return lon,lat
    groups=[[],[],[],[]]
    for y in range(42,524,11):
        for x in range(38,963,11):
            if not geom.contains(Point(*xy(x,y))):continue
            d=math.hypot((x-500)/353,(y-330)/191)
            k=0 if d<.83 else 1 if d<1.04 else 2 if d<1.25 else 3
            groups[k].append(f'M{x} {y}h.1')
    palette=['#183450','#2b4b68','#477092','#6385a0']
    return ''.join('<path stroke-linecap="round" fill="none" stroke="'+palette[i]+'" stroke-width="'+str([3.3,4.3,5.25,5.65][i])+'" d="'+''.join(grp)+'"/>' for i,grp in enumerate(groups))

def logo():
    el=list(ET.parse(MEDIA/'logo-white.svg').getroot())[1:]
    assert len(el)==32
    def paths(sub,x,y,w,bounds):
        left,top,right=bounds
        r=w/(right-left)
        return f'<g transform="translate({x:.4f} {y:.4f}) scale({r:.6f}) translate({-left} {-top})">'+''.join('<path d="'+c.get('d')+'"/>' for c in sub)+'</g>'
    return (paths(el[:6],278,167,444,(0,0,672.71))+
        paths(el[6:27],220,380,560,(762.82,37.71,1990.12))+
        paths(el[27:],400,466,200,(1166.34,200.63,1565.58)))

def create_card(plate):
    return f'''<svg width="1000" height="630" viewBox="0 0 1000 630" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">
<title>PacificLinks Korea</title>
<defs><clipPath id="trim"><rect width="1000" height="630" rx="51"/></clipPath>
<g id="plk">{logo()}</g>
<clipPath id="edge"><path d="M200 100H800V254H200ZM200 375H800V410H200Z"/></clipPath></defs>
<g clip-path="url(#trim)">
<image width="1000" height="630" xlink:href="data:image/jpeg;base64,{plate}"/>
{dotmap()}
<use xlink:href="#plk" fill="#001325" transform="translate(1 6)"/>
<use xlink:href="#plk" fill="#a9c2d6" transform="translate(0 2.4)"/>
<use xlink:href="#plk" fill="#e5f0f9"/>
<use xlink:href="#plk" fill="#ffffff" clip-path="url(#edge)"/>
</g></svg>'''

def run():
    with sync_playwright() as pw:
        b=pw.chromium.launch(headless=True,channel='chrome',args=['--force-color-profile=srgb'])
        plate=render_surfaces(b)
        card=create_card(plate)
        (MEDIA/'plk-card.svg').write_text(card,'utf8')
        print('card svg',len(card),'cover jpg',(MEDIA/'plk-cover-srgb.jpg').stat().st_size)
        a=b.new_page(viewport={'width':1024,'height':680},device_scale_factor=1)
        a.set_content('<body style="background:#eef4fa;margin:0;display:grid;place-items:center"><img height=630 width=1000 src="'+home.src("plk-card.svg")+'">')
        a.screenshot(path=QA/'vector.png')
        b.close()
if __name__=='__main__':run()
