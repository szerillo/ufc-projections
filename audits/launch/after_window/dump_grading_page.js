// dump the grading page text (#app) for a root, for byte comparison
const fs=require('fs'),path=require('path'),{JSDOM}=require('jsdom');const R=process.argv[2];
const get=u=>{const p=path.join(R,u.split('?')[0]);return fs.existsSync(p)?{ok:true,status:200,body:fs.readFileSync(p,'utf8')}:{ok:false,status:404,body:''}};
(async()=>{const idx=get('index.html').body;const app=get((idx.match(/form\/app\.js/)||['form/app.js'])[0]).body;
const dom=new JSDOM(idx.replace(/<script[^>]*src="[^"]*"[^>]*><\/script>/g,''),{url:'https://site.test/ufc-projections/',runScripts:'outside-only',pretendToBeVisual:true});const w=dom.window;
w.fetch=async u=>{const r=get(String(u).replace(/^https:\/\/site\.test\/ufc-projections\//,''));return{ok:r.ok,status:r.status,json:async()=>JSON.parse(r.body),text:async()=>r.body}};
w.scrollTo=()=>{};w.matchMedia=()=>({matches:false,addListener(){},addEventListener(){}});const errs=[];w.addEventListener('error',e=>errs.push(String(e.message)));
w.eval(app);w.location.hash='#/duration-grading';w.dispatchEvent(new w.HashChangeEvent('hashchange'));
for(let i=0;i<100;i++){await new Promise(r=>setTimeout(r,100));if(w.document.querySelectorAll('#app .stats div').length>=8)break;}
await new Promise(r=>setTimeout(r,300));const a=w.document.getElementById('app');console.log(a.innerHTML);if(errs.length)console.error('ERRORS',errs.join('|'));process.exit(0)})();
