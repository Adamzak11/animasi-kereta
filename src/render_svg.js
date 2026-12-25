// render_svg.js in.svg out.png skala   (SVG -> PNG lutsinar)
const {chromium}=require('playwright'),fs=require('fs');
(async()=>{const b=await chromium.launch();const jobs=process.argv.slice(2);
for(let i=0;i<jobs.length;i+=3){const s=fs.readFileSync(jobs[i],'utf8');const m=s.match(/width="([\d.]+)" height="([\d.]+)"/);
const p=await b.newPage({viewport:{width:Math.ceil(+m[1]),height:Math.ceil(+m[2])},deviceScaleFactor:+jobs[i+2]});
await p.setContent('<style>*{margin:0}svg{display:block}</style>'+s);await p.screenshot({path:jobs[i+1],omitBackground:true});await p.close();}
await b.close()})();
