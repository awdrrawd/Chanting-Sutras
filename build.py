# 用法：python build.py [經文資料夾名]（讀 sutras/<名>/sutra.txt，產生 sutra.js）
# 需要：pip install pypinyin opencc-python-reimplemented
import re, json, hashlib, sys
from pypinyin import pinyin, Style
from pypinyin.style import convert
from opencc import OpenCC
DIR='sutras/'+(sys.argv[1] if len(sys.argv)>1 else 'dizang')+'/'
TITLE=''
# 佛典特殊讀音：詞 → (拼音, 給語音引擎唸的同音字)
SPECIAL={'南無':('ná mó','拿摩'),'般若':('bō rě','波惹'),'阿耨多羅三藐三菩提':('ā nòu duō luó sān miǎo sān pú tí',None),
'菩薩':('pú sà',None),'摩訶':('mó hē',None),'伽藍':('qié lán','茄藍'),'忉利':('dāo lì','刀利'),'閻浮':('yán fú',None),
'長者':('zhǎng zhě','掌者'),'供養':('gòng yàng','共樣'),'偈':('jì','記'),'剎利':('chà lì','岔利'),'阿鼻':('ā bí',None),
'羼提':('chàn tí','懺提'),'阿僧祇':('ā sēng qí',None),'那由他':('nà yóu tā',None),'涅槃':('niè pán',None),
'三藏':('sān zàng','三葬'),'地藏':('dì zàng','地葬'),'塔寺':('tǎ sì',None),'優婆塞':('yōu pó sè','優婆色')}
t2s=OpenCC('t2s')
def readings(s):
    simp=t2s.convert(s); simp=simp if len(simp)==len(s) else s
    py=[]
    for chunk in re.findall(r'[\u3400-\u9fff]+|.',simp):
        py+= [x[0] for x in pinyin(chunk)] if re.match(r'[\u3400-\u9fff]',chunk) else ['']
    say=list(s)
    for w,(p,alt) in SPECIAL.items():
        for m in re.finditer(w,s):
            py[m.start():m.end()]=p.split()
            if alt: say[m.start():m.end()]=alt
    py=['zǐ' if p=='zi' else p for p in py]
    zy=[convert(p,Style.BOPOMOFO,False,default=p) if p else '' for p in py]
    say=''.join(say)
    return [s,py,zy,say,hashlib.md5(say.encode()).hexdigest()[:12],simp,t2s.convert(say)]
blocks=[]
for line in open(DIR+'sutra.txt',encoding='utf8'):
    line=line.strip()
    if not line: continue
    if line[0]=='@': TITLE=line[1:]; continue
    h=len(re.match('#*',line)[0]); y=int(line[0]=='|'); line=line.lstrip('#| ')
    units=[]
    for c in re.findall(r'[^。，；：？！]+[。，；：？！」』]*',line):
        while len(c)>26 and '、' in c[8:24]:
            i=c.rindex('、',8,24)+1; units.append(c[:i]); c=c[i:]
        units.append(c)
    blocks.append({'h':h,'y':y,'u':[readings(u) for u in units]})
chars=set(open('index.html',encoding='utf8').read()+'男女聲語音下載載入中生成自動開啟原版拼注音下載')
ui={c:t2s.convert(c) for c in chars if t2s.convert(c)!=c}
open(DIR+'sutra.js','w',encoding='utf8').write('window.SUTRA='+json.dumps({'title':TITLE,'ui':ui,'blocks':blocks},ensure_ascii=False,separators=(',',':'))+';\n')
