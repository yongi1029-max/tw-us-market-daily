// 共用小工具：抓 JSON、格式化數字、畫折線圖、判斷資料是否過期
const $=id=>document.getElementById(id);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmt=(v,d=2)=>v==null||isNaN(v)?'—':Number(v).toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d});
const sgn=(v,d=2,suf='%')=>v==null||isNaN(v)?'—':(v>0?'+':v<0?'−':'')+fmt(Math.abs(v),d)+suf;
const cls=v=>v>0?'up':v<0?'dn':'';
const getJSON=u=>fetch(u,{cache:'no-cache'}).then(r=>{if(!r.ok)throw new Error(u+' '+r.status);return r.json()});
// 由 "2026-12-14 10:47（台北）" 或 "2026-12-14" 取日期，回傳距今天數（台北時間）
function ageDays(t){const m=String(t||'').match(/(\d{4})-(\d{2})-(\d{2})/);if(!m)return null;
 const d=Date.UTC(+m[1],+m[2]-1,+m[3]);const now=new Date(Date.now()+8*3600e3);const today=Date.UTC(now.getUTCFullYear(),now.getUTCMonth(),now.getUTCDate());return Math.round((today-d)/864e5)}
function fail(id,what){const el=$(id);if(el)el.innerHTML=`<p class="warn">${esc(what)}暫時讀不到，請稍後重新整理。</p>`}
// 折線圖：series=[{v:[...],c:'var(--x)',w:3}]，labels=x 軸文字陣列
function lineChart(svg,labels,series,opt={}){
 const draw=()=>{const W=svg.clientWidth,H=svg.clientHeight;if(!W||!H)return;
  const L=opt.L||44,R=12,T=12,B=26;const all=series.flatMap(s=>s.v).filter(v=>v!=null);
  let mn=Math.min(...all),mx=Math.max(...all);const pad=(mx-mn)*.08||1;mn-=pad;mx+=pad;
  const n=labels.length,x=i=>L+i*(W-L-R)/Math.max(n-1,1),y=v=>T+(mx-v)/(mx-mn)*(H-T-B);
  let s='';const step=(mx-mn)/4;
  for(let k=0;k<=4;k++){const g=mn+k*step;s+=`<line x1="${L}" x2="${W-R}" y1="${y(g)}" y2="${y(g)}" stroke="currentColor" stroke-opacity=".12"/><text x="${L-6}" y="${y(g)+4}" text-anchor="end" font-size="12" fill="currentColor" opacity=".6">${g.toFixed(opt.dp??2)}</text>`}
  if(opt.zero&&mn<0&&mx>0)s+=`<line x1="${L}" x2="${W-R}" y1="${y(0)}" y2="${y(0)}" stroke="currentColor" stroke-opacity=".5" stroke-dasharray="4 4"/>`;
  const every=Math.ceil(n/(W<500?4:7));
  labels.forEach((t,i)=>{if(i%every&&i!=n-1)return;s+=`<text x="${x(i)}" y="${H-6}" text-anchor="${i==n-1?'end':'middle'}" font-size="12" fill="currentColor" opacity=".6">${esc(t)}</text>`});
  series.forEach(se=>{let d='',pen=false;se.v.forEach((v,i)=>{if(v==null){pen=false;return}d+=(pen?'L':'M')+x(i).toFixed(1)+' '+y(v).toFixed(1);pen=true});
   s+=`<path d="${d}" fill="none" stroke="${se.c}" stroke-width="${se.w||2.5}" ${se.dash?'stroke-dasharray="5 4"':''} stroke-linejoin="round"/>`;
   if(se.dot!==false){let i=se.v.length-1;while(i>0&&se.v[i]==null)i--;s+=`<circle cx="${x(i)}" cy="${y(se.v[i])}" r="4.5" fill="${se.c}"/>`}});
  svg.innerHTML=s};
 new ResizeObserver(draw).observe(svg);draw()}
