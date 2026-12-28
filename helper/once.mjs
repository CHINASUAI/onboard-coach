// One local gesture opens one NEW, unsent work session. No arbitrary text or command from storage.
import {execFile} from 'node:child_process';
import {promisify} from 'node:util';
import {randomUUID} from 'node:crypto';
import {readFile} from 'node:fs/promises';
import {route} from './route.mjs';
import {homedir} from 'node:os';
import {join} from 'node:path';
import {setTimeout as delay} from 'node:timers/promises';

const starter='我是 Mira 新手，请你作为我的上手教练，先问我一个问题，了解我的业务和使用需求。每次只教一个操作，告诉我做完会看到什么，等我完成后再继续。只讲解，不替我执行。';
const bin=join(homedir(),'.mirasim','bin',process.platform==='win32'?'mirasim.exe':'mirasim');
const cli=async (...args)=>{
  const {stdout}=await promisify(execFile)(bin,['ui-cli',...args],{windowsHide:true,timeout:8000,maxBuffer:16*1024*1024,encoding:'utf8'});
  return JSON.parse(stdout);
};
async function openStarter(){
  const r=await cli('ui','pane.prompt','--value',starter);
  if(r.command!=='pane.prompt'||r.result!=='opened') throw Error();
  console.log('Mira 已打开新会话。请在输入框核对提示词，尚未发送。');
}
// The optional handshake uses only a fresh nonce and a deadline in the user's plugin storage.
async function arm(dev){
  const manifest=JSON.parse(await readFile(new URL('../plugin.json',import.meta.url),'utf8'));
  const response=await cli('call','contribGet');
  const rows=response.frames?.find(frame=>frame.type==='contributions')?.rows || [];
  let id;
  try { id='plugin:'+route(rows,manifest.version,dev); }
  catch(error){console.error(error.message);process.exitCode=1;return;}

  async function slot(key,value){
    const action=value===undefined?'storage.get':'storage.set';
    const packet={id,session:'coach-once',action,args:{key,value}};
    const r=await cli('call','spaceAppCall','--args',JSON.stringify(packet));
    const reply=r.frames?.find(x=>x.type==='spaceAppResult');
    if(!reply?.ok) throw Error();
    return reply.data?.value;
  }
  const nonce=randomUUID(), until=Date.now()+90000;
  await slot('coach.arm',{nonce,until});
  console.log('90 秒内打开上手教练首页，看到「新会话」后点「我是新手」。按 Ctrl+C 退出。');
  while(Date.now()<until){
    await delay(800);
    if(await slot('coach.go')!==nonce) continue;
    const active=await slot('coach.arm');
    if(active?.nonce!==nonce||Date.now()>=until) break;
    await slot('coach.arm',{nonce,until:0});
    await openStarter();
    await slot('coach.opened',nonce);
    return;
  }
  console.log('等待已结束。没有发起新的请求。');
}
try{
  const mode=process.argv[2];
  if(mode==='--now') await openStarter();
  else if(mode==='--arm'||mode==='--dev') await arm(mode==='--dev');
  else {console.log('node helper/once.mjs --now | --arm | --dev');process.exitCode=2;}
}catch{
  console.error('未能确认结果。请先查看桌面 Mira 是否已打开草稿，再决定是否复制。');
  process.exitCode=1;
}
