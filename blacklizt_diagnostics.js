const now=()=>performance.now();
async function timed(name,fn){const start=now();try{return{name,ok:true,ms:Math.round(now()-start),detail:await fn()}}catch(e){return{name,ok:false,ms:Math.round(now()-start),detail:String(e?.message||e)}}}
export async function runDiagnostics(){
 const tests=[];
 tests.push(await timed('GitHub API',async()=>{const r=await fetch('https://api.github.com/repos/CT7-BX/BX-IA',{cache:'no-store'});if(!r.ok)throw Error('HTTP '+r.status);const d=await r.json();return d.full_name+' · '+d.default_branch}));
 tests.push(await timed('Wikipedia API',async()=>{const r=await fetch('https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch=BlackLizt&format=json&origin=*',{cache:'no-store'});if(!r.ok)throw Error('HTTP '+r.status);const d=await r.json();return(d.query?.search?.length||0)+' resultado(s)'}));
 tests.push(await timed('CDN Transformers.js',async()=>{const r=await fetch('https://cdn.jsdelivr.net/npm/@huggingface/transformers@4.3.2/package.json',{cache:'no-store'});if(!r.ok)throw Error('HTTP '+r.status);return'HTTP '+r.status}));
 tests.push(await timed('localStorage',async()=>{const k='blacklizt_diag_probe';localStorage.setItem(k,'ok');const ok=localStorage.getItem(k)==='ok';localStorage.removeItem(k);if(!ok)throw Error('Falha de leitura/escrita');return'Leitura e escrita OK'}));
 tests.push(await timed('Cache API',async()=>{if(!('caches'in window))throw Error('Cache API indisponível');const c=await caches.open('blacklizt-diagnostic-probe');await c.put('/blacklizt-diagnostic-probe',new Response('ok'));const r=await c.match('/blacklizt-diagnostic-probe');await caches.delete('blacklizt-diagnostic-probe');if(!r||await r.text()!=='ok')throw Error('Falha de leitura/escrita');return'Leitura e escrita OK'}));
 tests.push(await timed('Pesquisa web real',async()=>{const m=await import('./web_search.js');const r=await m.searchWeb('Python programming language');if(!r.length)throw Error('Nenhum resultado');return r.length+' fontes · '+[...new Set(r.slice(0,5).map(x=>x.source))].join(', ')}));
 return{at:new Date().toISOString(),online:navigator.onLine,webgpu:!!navigator.gpu,storage:await navigator.storage?.estimate?.()||null,tests};
}
export async function repairModelCache(){
 const removed=[];
 if('caches'in window)for(const k of await caches.keys())if(/transformers|huggingface|onnx|model/i.test(k)){if(await caches.delete(k))removed.push('cache '+k)}
 if(indexedDB.databases)for(const db of await indexedDB.databases())if(db.name&&/transformers|huggingface|onnx|model/i.test(db.name)){await new Promise(resolve=>{const q=indexedDB.deleteDatabase(db.name);q.onsuccess=q.onerror=q.onblocked=resolve});removed.push('banco '+db.name)}
 localStorage.removeItem('blacklizt_model_ready_v1');return removed;
}
export function downloadGeneratedFile(name,content,type='text/plain;charset=utf-8'){
 const blob=new Blob([content],{type}),url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1500);return blob.size;
}
