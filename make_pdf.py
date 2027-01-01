# 用法：python make_pdf.py [名稱]（先執行 build.py）
# 產生 pdf/<名稱>.pdf、<名稱>-pinyin.pdf、<名稱>-zhuyin.pdf
# pip install playwright pypdf && playwright install chromium
import sys, os, re, json, html
from playwright.sync_api import sync_playwright
from pypdf import PdfReader, PdfWriter
name=sys.argv[1] if len(sys.argv)>1 else 'dizang'
D=json.loads(open(f'sutras/{name}/sutra.js',encoding='utf8').read()[len('window.SUTRA='):].rstrip().rstrip(';'))

def zhuyin(c,z):  # 台灣式：注音直排在字的右側
    tone=next((t for t in 'ˊˇˋ˙' if t in z),''); base=''.join(f'<b>{s}</b>' for s in z if s!=tone)
    light=f'<b>{tone}</b>' if tone=='˙' else ''; side=f'<em>{tone}</em>' if tone and tone!='˙' else ''
    return f'<span class="z">{c}<i>{light}{base}</i>{side}</span>'
def text(units,mode):
    out=''
    for u in units:
        for j,c in enumerate(u[0]):
            r=u[mode][j] if mode else ''
            out+=html.escape(c) if not r else f'<ruby>{c}<rt>{r}</rt></ruby>' if mode==1 else zhuyin(c,r)
    return out

def page(mode):
    body=[]; toc=[]; titles=[]; prev=0
    for b in D['blocks']:
        plain=''.join(u[0] for u in b['u'])
        if b['h']:
            plain=plain.rstrip('。'); n=len(titles); titles.append((b['h'],plain))
            toc.append(f'<a class="t{b["h"]}" href="#h{n}">{plain}</a>')
            new='' if b['h']==2 and prev==1 else ' new'   # 卷名與首品同頁
            inner=re.sub('。','',text(b['u'],mode))
            body.append(f'<h{b["h"]} id="h{n}" class="{new}">{inner}</h{b["h"]}>')
        else:
            body.append(f'<p class="{"y" if b["y"] else ""}">{text(b["u"],mode)}</p>')
        prev=b['h']
    lh={0:1.9,1:2.5,2:2.1}[mode]
    return titles,f'''<!doctype html><meta charset="utf-8"><title>{D["title"]}</title><style>
body{{font-family:"Noto Serif CJK TC","Noto Serif TC","Songti TC",PMingLiU,serif;font-size:14pt;line-height:{lh};margin:0}}
h1,h2,.y,.cover{{text-align:center}}h1{{font-size:20pt}}h2{{font-size:16pt}}h1,h2{{break-after:avoid;margin:.5em 0}}.new{{break-before:page}}
p{{margin:0 0 .5em}}p.y{{margin:0}}.cover{{font-size:26pt;margin:0 0 .6em}}
nav a{{display:block;color:#000;text-decoration:none;font-size:13pt;line-height:1.9;border-bottom:1px dotted #999}}nav .t2{{padding-left:2em}}
ruby{{display:inline-block;display:ruby;}}rt{{font-size:.42em;padding:0 .25em}}
.z{{display:inline-block;position:relative;padding-right:.72em;line-height:1.3;vertical-align:middle}}
.z i{{position:absolute;right:.6em;top:50%;transform:translateY(-50%);font-style:normal;font-size:.38em;width:1em}}
.z b{{display:block;font-weight:400;line-height:1;text-align:center}}
.z em{{position:absolute;right:0;top:32%;font-style:normal;font-size:.38em;line-height:1}}
</style><div class="cover">{D["title"]}</div><nav>{"".join(toc)}</nav>'''+''.join(body)

def bookmarks(path,titles):  # 重建書籤，避免標音混進書籤文字
    r=PdfReader(path); pages=[]
    def walk(items):
        for it in items:
            if isinstance(it,list): walk(it)
            else: pages.append(r.get_destination_page_number(it))
    walk(r.outline); assert len(pages)==len(titles),(len(pages),len(titles))
    w=PdfWriter(clone_from=r); del w._root_object['/Outlines']; parent=None
    for (h,t),p in zip(titles,pages):
        item=w.add_outline_item(t,p,parent=parent if h==2 else None)
        if h==1: parent=item
    w.page_mode='/UseOutlines'; w.write(path)

os.makedirs('pdf',exist_ok=True)
with sync_playwright() as p:
    br=p.chromium.launch(); pg=br.new_page()
    for mode,suffix in enumerate(['','-pinyin','-zhuyin']):
        titles,doc=page(mode); path=f'pdf/{name}{suffix}.pdf'
        pg.set_content(doc); pg.pdf(path=path,format='A4',outline=True,tagged=True,margin=dict(top='18mm',bottom='18mm',left='17mm',right='17mm'))
        bookmarks(path,titles)
    br.close()
