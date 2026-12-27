from pathlib import Path
p = Path('index.html')
t = p.read_text(encoding='utf-8')
assert 'async function loadModel' in t
t = t.replace('@huggingface/transformers@3.7.2', '@huggingface/transformers@4.3.2')
old = "generator=await pipeline('text-generation',MODEL,{device,dtype:'q4',progress_callback:progress});"
new = "const _opts={device,dtype:'q4'};if(!localStorage.getItem('blacklizt_model_ready_v1'))_opts.progress_callback=progress;generator=await pipeline('text-generation',MODEL,_opts);"
if old in t:
    t = t.replace(old, new, 1)
old2 = "generator=await pipeline('text-generation',MODEL,{device:'wasm',dtype:'q4',progress_callback:progress})"
new2 = "const _opts2={device:'wasm',dtype:'q4'};if(!localStorage.getItem('blacklizt_model_ready_v1'))_opts2.progress_callback=progress;generator=await pipeline('text-generation',MODEL,_opts2)"
if old2 in t:
    t = t.replace(old2, new2, 1)
t = t.replace("register('./sw.js?v=6'", "register('./sw.js?v=7'")
t = t.replace("register('./sw.js?v=5'", "register('./sw.js?v=7'")
p.write_text(t, encoding='utf-8')
print('ok', len(t), '4.3.2' in t)
