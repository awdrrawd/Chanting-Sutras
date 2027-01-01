// 背景執行緒：下載中文 Kokoro 模型，並在本機生成語音
import {KokoroTTS} from 'https://cdn.jsdelivr.net/npm/@uzen/kokoro-js@1.2.4/dist/kokoro.web.js';
const ID='onnx-community/Kokoro-82M-v1.1-zh-ONNX';
let tts,chain;

async function load(dtype){
  tts=await KokoroTTS.from_pretrained(ID,{dtype,device:'webgpu',voicePath:`https://huggingface.co/${ID}/resolve/main/voices`,
    progress_callback:p=>{if(p.status==='progress'&&p.file.endsWith('.onnx'))postMessage({progress:Math.round(p.progress)})}});
  postMessage({ready:true});
}
// 模型不提供逐字時間：把字平均分配在「有聲音」的區段，略過停頓
function timing(x,rate,n){
  const size=Math.round(rate/100),e=[];
  for(let i=0;i<x.length;i+=size){let s=0;for(const v of x.subarray(i,i+size))s+=v*v;e.push(Math.sqrt(s/size))}
  const th=e.reduce((a,b)=>Math.max(a,b),0)*.05,voiced=[];
  e.forEach((v,i)=>{if(v>th)voiced.push(i/100)});
  const t=[];for(let j=0;j<n;j++)t.push(voiced[Math.floor(j*voiced.length/n)]||0);
  t.push(voiced[voiced.length-1]||x.length/rate);return t;
}
onmessage=({data})=>{
  if(data.init){chain=load(data.init).catch(()=>postMessage({fail:true}));return}
  chain=chain.then(async()=>{
    try{const a=await tts.generate(data.text,{voice:data.voice,speed:1});
      postMessage({job:data.job,blob:a.toBlob(),times:timing(a.audio,a.sampling_rate,data.n)})}
    catch(e){postMessage({job:data.job,error:true})}
  });
};
