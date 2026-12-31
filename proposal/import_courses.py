"""Refresh the local course index from a saved public /golf/global page.

Run python proposal/import_courses.py path/to/global.html and review the diff
before rebuilding. No remote request is made by this script or the site build.
"""
import html
import json
from pathlib import Path
import re
import sys

def extract(source):
    def field(text,pattern):
        match=re.search(pattern,text)
        return html.unescape(match[1]).strip() if match else ''

    zones=dict(re.findall(r'data-golf-zone="(\w+)" data-zone-name="([^"]+)"',source))
    countries=dict(re.findall(r'data-golf-chip="([A-Z]+)" data-name="([^"]+)"',source))
    courses=[]
    for card in re.findall(r'<li class="[^"]*golf-course" (.*?)</li>',source,re.S):
        attrs=dict(re.findall(r'data-([\w-]+)="([^"]*)"',card.split('>')[0]))
        code=attrs['country']
        ident=field(card,r'href="/golf/global/(\d+)"')
        name=field(card,r'card__link" [^>]*>([^<]+)')
        if not ident or not name or code not in countries or attrs['zone'] not in zones:
            raise ValueError(card[:330])
        courses.append(dict(id=ident,country=code,zone=attrs['zone'],area=html.unescape(attrs.get('area-name','')),
                            rate=attrs.get('rate',''),name=name,place=field(card,r'golf-course__place">([^<]+)'),
                            en=field(card,r'golf-course__en"[^>]*>([^<]+)'),limit=field(card,r'golf-course__limit">([^<]+)')))
    total=field(source,r'data-golf-chip="">.*?data-golf-num>([\d,]+)')
    if len(courses)!=int(total.replace(',','')) or len({row['id'] for row in courses})!=len(courses):
        raise ValueError('Incomplete course list or duplicate course ID')
    return dict(zones=zones,countries=countries,courses=courses)

if __name__=='__main__':
    data=extract(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))
    print(len(data['countries']),len(data['courses']),{c['rate'] for c in data['courses']})
    Path(__file__).with_name('courses.json').write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
