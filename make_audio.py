# 預先產生語音包（含逐字時間）。需要網路；先執行 build.py
# pip install -U edge-tts
# 用法：python make_audio.py f1   （f1 f2 女聲，m1 m2 男聲；中斷後重跑會接續）
import sys, json, os, asyncio, edge_tts
V={'f1':'zh-TW-HsiaoChenNeural','f2':'zh-TW-HsiaoYuNeural','m1':'zh-TW-YunJheNeural','m2':'zh-CN-YunxiNeural'}
key=sys.argv[1]
data=json.loads(open('sutra.js',encoding='utf8').read()[len('window.SUTRA='):].rstrip().rstrip(';'))
units=[u for b in data['blocks'] for u in b['u']]

async def make(say,path):
    audio=bytearray(); words=[]
    async for c in edge_tts.Communicate(say,V[key],boundary='WordBoundary').stream():
        if c['type']=='audio': audio+=c['data']
        elif c['type']=='WordBoundary': words.append((c['offset']/1e7,c['duration']/1e7,c['text']))
    assert words,'沒有收到時間資料'
    times=[None]*len(say); pos=0; end=0
    for start,dur,w in words:
        i=say.find(w,pos)
        if i<0: continue
        for k in range(len(w)): times[i+k]=start+dur*k/len(w)
        pos=i+len(w); end=start+dur
    han=[]; last=0
    for ch,t in zip(say,times):
        if '\u3400'<=ch<='\u9fff':
            last=last if t is None else t; han.append(round(last,3))
    open(path+'.mp3','wb').write(audio)
    json.dump(han+[round(end,3)],open(path+'.json','w'))

async def main():
    os.makedirs('audio/'+key,exist_ok=True)
    for n,u in enumerate(units):
        path=f'audio/{key}/{u[4]}'
        if os.path.exists(path+'.json'): continue
        for attempt in range(3):
            try: await make(u[3],path); break
            except Exception as e:
                if attempt==2: raise
                await asyncio.sleep(5)
        print(n+1,'/',len(units),end='\r')
    json.dump([k for k in V if os.path.isdir('audio/'+k)],open('audio/voices.json','w'))
asyncio.run(main())
