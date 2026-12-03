const repo="luciferbelzebob3-afk/DONNYBOYCZ-BUILD-SERVER";
const raw="https://raw.githubusercontent.com/"+repo+"/main/";
const json=(v,status=200)=>Response.json(v,{status,headers:{"Cache-Control":"no-store"}});
async function gh(env,path,options={}) {
 const r=await fetch("https://api.github.com/repos/"+repo+"/"+path,{...options,headers:{"Authorization":"Bearer "+env.GITHUB_TOKEN,"User-Agent":"DonnyBuildGateway","Accept":"application/vnd.github+json","Content-Type":"application/json"}});
 if(!r.ok)throw Error("GitHub "+r.status);
 return r.status===204?null:r.json();
}
async function hash(v){return Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",new TextEncoder().encode(JSON.stringify(v))))).map(x=>x.toString(16).padStart(2,"0")).join("");}
export default {async fetch(req,env){
 const u=new URL(req.url);
 if(u.pathname==='/health'&&req.method==='GET')return json({service:'donny-build-api',version:2,configured:!!env.GITHUB_TOKEN&&/^[a-f0-9]{64}$/.test(env.SDK_SHA256||''),github_token_configured:!!env.GITHUB_TOKEN,sdk_digest_configured:/^[a-f0-9]{64}$/.test(env.SDK_SHA256||'')});
 if(u.pathname==="/v1/jobs"&&req.method==="POST"){
  if(Number(req.headers.get("content-length")||0)>4096)return json({error:"too_large"},413);
  let b;try{const t=await req.text();if(t.length>4096)return json({error:"too_large"},413);b=JSON.parse(t);}catch{return json({error:"invalid_json"},400);}
  if(!b||typeof b.id!=="string"||typeof b.repository!=="string"||typeof b.revision!=="string"||typeof b.subdir!=="string"||(b.sdk_sha256!=null&&b.sdk_sha256!==env.SDK_SHA256)||! /^[a-f0-9]{64}$/.test(env.SDK_SHA256||""))return json({error:"invalid_identity"},400);
  const c=await (await fetch(raw+"distribution/source-catalog.json")).json();
  const matches=c.applications.filter(a=>a.id===b.id&&a.repository===b.repository&&a.revision===b.revision&&a.subdir===b.subdir);
  if(matches.length!==1)return json({error:"unknown_application"},404);
  const a=matches[0];
  const allowed=["MIT","BSD-2-Clause","BSD-3-Clause","ISC","BSL-1.0","Unlicense","CC0-1.0","0BSD","Apache-2.0","BSD-4-Clause","Zlib","GPL-2.0-only","GPL-2.0-or-later","GPL-3.0-only","GPL-3.0-or-later","AGPL-3.0-only","AGPL-3.0-or-later","MPL-2.0","LGPL-2.1-only","LGPL-2.1-or-later","LGPL-3.0-only","LGPL-3.0-or-later"];
  if(!allowed.includes(a.license)){
   const r=await fetch("https://api.github.com/repos/"+a.repository+"/license?ref="+encodeURIComponent(a.revision),{headers:{"Authorization":"Bearer "+env.GITHUB_TOKEN,"User-Agent":"DonnyBuildGateway","Accept":"application/vnd.github+json"}});
   if(r.status===404)return json({error:"license_not_verified"},403);
   if(!r.ok)return json({error:"license_check_unavailable"},503);
   const evidence=await r.json();
   if(!allowed.includes(evidence.license?.spdx_id))return json({error:"license_not_verified"},403);
   a.license=evidence.license.spdx_id;
  }
  const id=await hash([a.repository.toLowerCase(),a.revision,a.subdir,env.SDK_SHA256,"cs"]);
  return env.QUEUE.get(env.QUEUE.idFromName("global")).fetch("https://internal/jobs/"+id,{method:"POST",body:JSON.stringify(a)});
 }
 if(req.method==="GET"&&/^\/v1\/jobs\/[a-f0-9]{64}$/.test(u.pathname))return env.QUEUE.get(env.QUEUE.idFromName("global")).fetch("https://internal"+u.pathname.slice(3));
 return json({error:"not_found"},404);
}};
export class Queue {
 constructor(ctx,env){this.ctx=ctx;this.env=env;}
 async fetch(req){
 const id=new URL(req.url).pathname.split("/").pop();
 if(req.method==="POST"){
  const app=await req.json();
  const result=await this.ctx.storage.transaction(async tx=>{
   const old=await tx.get("job:"+id);if(old)return {job:old};
   const now=Date.now(),quota=await tx.get("quota")||{start:now,count:0};
   if(now-quota.start>=3600000){quota.start=now;quota.count=0;}
   if(quota.count>=4)return {limited:true};
   quota.count++;await tx.put("quota",quota);
   const job={id,app,state:"queued",created:now};await tx.put("job:"+id,job);return {job,new:true};
  });
  if(result.limited)return json({error:"rate_limit"},429);
  if(result.new){
   try{await gh(this.env,"actions/workflows/catalog-build.yml/dispatches",{method:"POST",body:JSON.stringify({ref:"main",inputs:{request_id:id,batch_size:"1"}})});}
   catch{result.job.state="dispatch_unknown";await this.ctx.storage.put("job:"+id,result.job);}
  }
  return json(result.job,202);
 }
 const job=await this.ctx.storage.get("job:"+id);if(!job)return json({error:"not_found"},404);
 try{
 const releases=await (await fetch(raw+"distribution/catalog.json")).json();
 const ready=releases.applications.find(a=>a.id===job.app.id&&a.repository===job.app.repository&&a.revision===job.app.revision&&(a.subdir||".")===job.app.subdir&&a.sdk_sha256===this.env.SDK_SHA256);
 if(ready)return json({...job,state:"ready",download_url:ready.download_url,sha256:ready.sha256,api_version:ready.api_version,target:ready.target});
 const runs=await gh(this.env,"actions/workflows/catalog-build.yml/runs?event=workflow_dispatch&per_page=100");
 const run=runs.workflow_runs.find(r=>r.display_title==="catalog "+id&&Date.parse(r.created_at)>=job.created-60000);
 if(!run)return json(job);
 const jobs=await gh(this.env,"actions/runs/"+run.id+"/jobs?per_page=100");
 const publication=jobs.jobs.find(j=>j.name==="publish");
 const build=jobs.jobs.find(j=>j.name.startsWith("trial-"));
 let state=run.status==="completed"?(run.conclusion==="success"?"awaiting_publication":"failed"):"preparing";
 let step=null;
 if(publication?.status==="in_progress"){state="awaiting_publication";step="Publish eligible translated FAPs";}
 else if(build&&run.status!=="completed"){
 step=build.steps.find(s=>s.status==="in_progress")?.name||null;
 state=step==="Translate"?"translating":step==="Build translated FAP"?"compiling":step==="Validate FAP including cache hits"?"validating":"preparing";
 }
 if(run.status==="completed"&&build?.conclusion==="success"&&["success","failure"].includes(publication?.conclusion)){state="publication_blocked";}
 return json({...job,state,step,run_id:run.id});
 }catch{return json({...job,status_unavailable:true});}
 }
}
