// Browser interaction test using the existing esbuild binary and a local Chrome installation.
import test from 'node:test';
import assert from 'node:assert/strict';
import {build} from 'esbuild';
import {mkdtemp, writeFile, readFile} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import path from 'node:path';
import {spawn} from 'node:child_process';

test('Capture controls, polling, reconnection and source selection in Chrome', async () => {
  const dir = await mkdtemp(path.join(tmpdir(),'netshield-browser-'));
  const bundle = await build({stdin:{contents:`
    import React from 'react';
    import {createRoot} from 'react-dom/client';
    import {CaptureMonitor} from './src/components/CaptureMonitor';
    const root = createRoot(document.querySelector('#app'));
    let state = 'stopped', starts = 0, stops = 0, outage = false;
    const calls = [];
    window.fetch = async (url, opts) => {
      if (opts.headers.Authorization !== 'Bearer test') throw Error('wrong token');
      calls.push(url);
      if(outage) throw Error('offline');
      let result = {};
      if(url.endsWith('interfaces')) result = {interfaces:['lo0']};
      if(url.endsWith('status')) result = {state,packets:7,parsed:7};
      if(url.includes('stats?')) result = {total:1,normal:0,attacks:1,recent:[{
        id:'1',timestamp:1,src_ip:'127.0.0.1',dst_ip:'127.0.0.2',src_port:10,dst_port:20,
        proto:'udp',prediction:1,attack_probability:.8,model:'capture_tree'}]};
      if(url.endsWith('/start')) {if(JSON.parse(opts.body).interface!=='lo0')throw Error('bad interface'); state='running'; starts++;}
      if(url.endsWith('/stop')) {state='stopped'; stops++;}
      return {ok:true,json:async()=>result};
    };
    const pause = ms=>new Promise(resolve=>setTimeout(resolve,ms));
    async function until(fn) {for(let i=0;i<60;i++){if(fn())return; await pause(100);}throw Error('Timed out: '+fn);}
    const button = text=>[...document.querySelectorAll('button')].find(b=>b.textContent===text);
    (async()=>{
      root.render(<CaptureMonitor/>);
      await until(()=>document.querySelector('input'));
      const input=document.querySelector('input');
      Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set.call(input,'test');
      input.dispatchEvent(new Event('input',{bubbles:true}));
      await until(()=>document.querySelector('select')?.value==='lo0');
      button('Start live capture').click();
      await until(()=>document.querySelector('[role=status]').textContent==='running');
      if(!document.body.innerText.includes('Predicted attack')) throw Error('Missing feed');
      button('Restart capture').click();
      await until(()=>starts===2 && !button('Stop capture').disabled);
      button('Stop capture').click();
      await until(()=>stops===2 && document.querySelector('[role=status]').textContent==='stopped');
      const source=document.querySelector('[aria-label="Capture prediction source"]');
      source.value='pcap';source.dispatchEvent(new Event('change',{bubbles:true}));
      await until(()=>calls.some(url=>url.endsWith('source=pcap')));
      outage=true; await until(()=>document.body.innerText.includes('offline'));
      outage=false; await until(()=>document.querySelector('[role=status]').textContent==='stopped');
      document.documentElement.dataset.result='passed';
    })().catch(e=>document.documentElement.dataset.result=e.message);
  `,loader:'jsx',resolveDir:process.cwd()},bundle:true,write:false,jsx:'automatic',define:{'process.env.NODE_ENV':'"production"'}});
  const page=path.join(dir,'index.html');
  await writeFile(path.join(dir,'test.js'),bundle.outputFiles[0].text);
  await writeFile(page,'<!doctype html><div id="app"></div><script>onerror=(message)=>document.documentElement.dataset.result=message</script><script src="test.js"></script>');
  const chrome=process.env.CHROME_BIN || (process.platform==='darwin' ? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' : 'google-chrome');
  const proc=spawn(chrome,['--headless','--disable-gpu','--disable-background-networking','--no-first-run',
    '--remote-debugging-port=0','--user-data-dir='+dir,'about:blank'],{stdio:'ignore'});
  let next=0, ws;
  const pending=new Map();
  function command(method,params={},sessionId){
    const id=++next;
    return new Promise((resolve,reject)=>{
      const timer=setTimeout(()=>{pending.delete(id);reject(Error('Timeout '+method));},15000);
      pending.set(id,reply=>{clearTimeout(timer);pending.delete(id);reply.error?reject(Error(reply.error.message)):resolve(reply.result);});
      ws.send(JSON.stringify({id,method,params,sessionId}));
    });
  }
  try{
    let endpoint;
    for(let i=0;i<200&&!endpoint;i++){
      try{
        const [port,route]=(await readFile(path.join(dir,'DevToolsActivePort'),'utf8')).trim().split('\n');
        if(port && route)endpoint='ws://127.0.0.1:'+port+route;
      }catch{}
      await new Promise(resolve=>setTimeout(resolve,100));
    }
    assert.ok(endpoint,'Chrome remote debugging startup');
    ws=new WebSocket(endpoint);
    await new Promise((resolve,reject)=>{ws.onopen=resolve;ws.onerror=reject;});
    ws.onmessage=event=>{const reply=JSON.parse(event.data);pending.get(reply.id)?.(reply);};
    const {targetId}=await command('Target.createTarget',{url:'about:blank'});
    const {sessionId}=await command('Target.attachToTarget',{targetId,flatten:true});
    const deployed = process.env.NETSHIELD_REPLAY_TEST_URL;
    if(deployed){
      const url=new URL(deployed);
      assert.equal(url.hostname,'127.0.0.1');
      await command('Page.addScriptToEvaluateOnNewDocument',{source:"localStorage.setItem('netshield_onboarding_completed','true')"},sessionId);
    }
    await command('Page.navigate',{url:deployed || 'file://'+page},sessionId);
    if(deployed){
      const expression = `(async()=>{
        const wait=async fn=>{for(let i=0;i<100;i++){if(fn())return;await new Promise(r=>setTimeout(r,100));}throw Error('Timeout '+fn);};
        const nav=()=>[...document.querySelectorAll('button')].find(b=>b.textContent.includes('Traffic Monitor'));
        await wait(nav);nav().click();
        const input=()=>document.querySelector('[aria-label="Operator token"]');
        await wait(input);
        Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set.call(input(),${JSON.stringify(process.env.NETSHIELD_CAPTURE_TOKEN)});
        input().dispatchEvent(new Event('input',{bubbles:true}));
        await wait(()=>document.body.innerText.includes('No captured flows classified yet.'));
        const source=document.querySelector('[aria-label="Capture prediction source"]');
        source.value='pcap';source.dispatchEvent(new Event('change',{bubbles:true}));
        await wait(()=>document.body.innerText.includes('192.0.2.11:1010') && document.body.innerText.includes('capture_tree'));
        document.documentElement.dataset.result='passed';
      })().catch(e=>document.documentElement.dataset.result=e.message)`;
      await command('Runtime.evaluate',{expression,awaitPromise:true},sessionId);
    }
    let value;
    for(let i=0;i<120&&!value;i++){
      await new Promise(resolve=>setTimeout(resolve,200));
      const {result}=await command('Runtime.evaluate',{expression:'document.documentElement.dataset.result'},sessionId);
      value=result.value;
    }
    assert.equal(value,'passed');
  }finally{ws?.close();proc.kill();}
});
