const enc=s=>encodeURIComponent(s);
async function get(url){const c=new AbortController();const t=setTimeout(()=>c.abort(),10000);try{const r=await fetch(url,{signal:c.signal,headers:{Accept:"application/json"}});if(!r.ok)throw new Error("HTTP "+r.status);return await r.json()}finally{clearTimeout(t)}}
export async function searchWeb(query){
 const q=String(query||"").trim().slice(0,240);if(!q)throw new Error("Consulta vazia");
 const tasks=[
  get("https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch="+enc(q)+"&utf8=1&format=json&srlimit=5&origin=*").then(d=>(d.query?.search||[]).map(x=>({title:x.title,snippet:String(x.snippet||"").replace(/<[^>]*>/g,""),url:"https://en.wikipedia.org/wiki/"+encodeURIComponent(x.title.replace(/ /g,"_")),source:"Wikipedia"}))),
  get("https://api.stackexchange.com/2.3/search/advanced?site=stackoverflow&order=desc&sort=relevance&q="+enc(q)+"&pagesize=5&filter=default").then(d=>(d.items||[]).map(x=>({title:x.title,snippet:"Pergunta no Stack Overflow · "+(x.answer_count||0)+" respostas · "+(x.is_answered?"respondida":"sem resposta aceita"),url:x.link,source:"Stack Overflow"}))),
  get("https://api.github.com/search/repositories?q="+enc(q)+"&sort=stars&order=desc&per_page=5").then(d=>(d.items||[]).map(x=>({title:x.full_name,snippet:(x.description||"Repositório GitHub")+" · ★ "+x.stargazers_count+" · "+(x.language||"linguagem não informada"),url:x.html_url,source:"GitHub"}))),
  get("https://api.duckduckgo.com/?q="+enc(q)+"&format=json&no_html=1&skip_disambig=1").then(d=>{const a=[];if(d.AbstractText)a.push({title:d.Heading||q,snippet:d.AbstractText,url:d.AbstractURL||"https://duckduckgo.com/?q="+enc(q),source:"DuckDuckGo"});for(const x of d.RelatedTopics||[]){if(x.Text&&x.FirstURL)a.push({title:x.Text.slice(0,100),snippet:x.Text,url:x.FirstURL,source:"DuckDuckGo"});if(x.Topics)for(const y of x.Topics)if(y.Text&&y.FirstURL)a.push({title:y.Text.slice(0,100),snippet:y.Text,url:y.FirstURL,source:"DuckDuckGo"})}return a.slice(0,5)})
 ];
 const settled=await Promise.allSettled(tasks);const all=[];for(const r of settled)if(r.status==="fulfilled")all.push(...r.value);if(!all.length)throw new Error("As fontes de pesquisa não responderam. Verifique a conexão e tente novamente.");
 const seen=new Set();return all.filter(x=>x.url&&!seen.has(x.url)&&seen.add(x.url)).slice(0,12);
}
