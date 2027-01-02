"""Run python proposal/leaflet/assemble.py. Keep the initial HQ proposal unchanged."""
from pathlib import Path
import json, sys
from conditions import conditions
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import build as home
import branch_pages
import sales_cards
def get(file):
    return (HERE/file).read_text(encoding='utf8')
def make():
    products=home.products
    for p in products:
        p['conditions']=[conditions(p,j) for j in range(len(p['options']))]
    assert sum(len(p['conditions']) for p in products)==25
    t=home.read('main.jinja')
    t=t[:t.index('<dialog id="detail"')]+get('guide.jinja')+'\n'+t[t.index("{% include 'leaflet/compare.jinja' %}"):]
    t=t.replace("상세 조건 {{icon('arrow')}}","상품 안내서 {{icon('arrow')}}").replace("""class="point">{{icon('check')}}{{p.benefit}}""","""class="point">{{icon('coins' if p.category==3 else 'flag')}}{{p.benefit}}""").replace("""class="point">{{icon('check')}}{{p.points""","""class="point">{{icon('date' if p.category!=4 else 'pin')}}{{p.points""")
    js=home.read('site.js')
    js=js[:js.index('function detail(id)')]+get('content.js')+'\n'+get('guide.js')+'\n'+get('inline.js')+'\n'+js[js.index("function homeAction("):]
    js+="""
const [routeId,routeOption]=location.hash.slice(1).split('/');
if(items.find(p=>p.id===routeId)?.options[Number(routeOption)-1])storedPlans.set(routeId,Number(routeOption)-1);
if(items.some(p=>p.id===routeId))detail(routeId);
else if(!routeId && document.body.dataset.entry==='guide')detail('refund-5');
"""
    css=home.read('style.css')+'\n'+get('guide.css')+'\n'+get('paper.css')+'\n'+get('club.css')
    card=home.read('media/plk-card.svg').split('</title>',1)[1].split('</svg>')[0]
    emblem='<symbol id="plk-platinum" viewBox="0 0 1000 630" xmlns:xlink="http://www.w3.org/1999/xlink">'+card+'</symbol>'
    svg=home.read('icons.svg').replace('</defs>',get('symbols.svg')+emblem+'</defs>')
    data={k:getattr(home,k) for k in 'hq products categories counts menus years highlights benefits lineup courses tours life news faq url src'.split()}
    data.update(countries=json.loads(home.read('countries.json')),js=js,icons=svg,inline_guides=True)
    branch_pages.render(home,data)
    data['home_title']='멤버십 상품 안내'
    for variant in ('site', 'guide', 'portable'):
        portable=variant=='portable'
        root='https://pacificlinkskorea.gssem.kr/' if portable else '../' if variant=='guide' else ''
        data.update(branch_pages.navigation(home,root,standalone=True))
        data['share']=sales_cards.homepage() if variant=='site' else None
        prefix='proposal/media/' if variant=='site' else 'media/'
        asset=home.src if portable else lambda name:home.media_url(prefix,name)
        data.update(asset=asset,portable=portable,style=css.replace('@symbols-url',asset('club-symbols.ttf')))
        data['guide_pdf']=('https://pacificlinkskorea.gssem.kr/' if portable else '../' if variant=='guide' else '')+'output/pdf/PLK-Membership.pdf'
        # Only a deliberately prepared stylesheet can enter the public site.
        selected=home.ROOT/'selected-style.css'
        if variant=='site' and selected.is_file():
            data['style']+='\n'+selected.read_text(encoding='utf8')
        html=home.env.from_string(t).render(**data)
        if variant=='site':
            out=home.ROOT.parent/'index.html'
            entry='home'
        else:
            out=home.OUTPUT/'PLK-Seoul-Membership.html' if portable else home.ROOT/'membership.html'
            entry='guide'
        out.write_text(html.replace('<body id="top">',f'<body id="top" data-entry="{entry}">'),encoding='utf8')
        print(out.name,out.stat().st_size)
if __name__=='__main__':make()
