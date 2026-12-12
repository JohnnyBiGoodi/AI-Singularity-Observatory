/* Orbit Plot 1.1.0 | MIT | see NOTICE.txt */
window.OrbitPlot=(()=>{
 const NS='http://www.w3.org/2000/svg';
 function node(parent,tag,attrs={},content){
  const el=document.createElementNS(NS,tag);
  for(const [k,v] of Object.entries(attrs))el.setAttribute(k,v);
  if(content!==undefined)el.textContent=content;
  parent?.append(el);return el;
 }
 function frontier(points){
  return points.filter(a=>!points.some(b=>b.x<=a.x&&b.y>=a.y&&(b.x<a.x||b.y>a.y))).sort((a,b)=>a.x-b.x);
 }
 function fmt(n){return Number(n.toPrecision(5)).toLocaleString('ru-RU',{maximumFractionDigits:7})}
 function draw(host,rows,opt){
  const W=Math.max(310,Math.round(host.clientWidth*opt.zoom)), H=W<600?365:402;
  const small=W<600,L=small?52:76,R=W-(small?30:51),T=46,B=H-69;
  const svg=node(null,'svg',{xmlns:NS,width:W,height:H,viewBox:'0 0 '+W+' '+H,'font-family':'Arial, sans-serif','font-size':small?11:13,fill:'#b6c8de',role:'group','aria-label':opt.title});
  host.replaceChildren(svg);
  const line=(x1,y1,x2,y2,extra={})=>node(svg,'line',{x1,y1,x2,y2,stroke:'#29405a',...extra});
  const text=(x,y,v,anchor='middle',extra={})=>node(svg,'text',{x,y,'text-anchor':anchor,...extra},v);
  const logY=opt.log&&!opt.pareto,logX=opt.log&&opt.pareto;
  const transform=(n,b)=>b?Math.log10(n):n;
  const inverse=(n,b)=>b?10**n:n;
  function domain(vals,log,zero){
   let a=Math.min(...vals),b=Math.max(...vals);
   if(log&&a<=0)throw Error('Логарифм определён только для положительных значений.');
   a=transform(a,log);b=transform(b,log);
   let delta=b-a||Math.abs(b)*.1||1;
   return [zero?0:a-delta*.06,b+delta*.08];
  }
  let [x0,x1]=domain(rows.map(r=>r.x),logX,false);
  if(opt.date&&new Set(rows.map(r=>r.x)).size===1){x0=rows[0].x-86400000;x1=rows[0].x+86400000}
  if(!opt.date&&!logX)x0=Math.max(0,x0);
  const [y0,y1]=opt.percent?[0,100]:domain(rows.flatMap(r=>[r.low??r.y,r.high??r.y]),logY,!logY);
  const X=x=>L+(transform(x,logX)-x0)/(x1-x0)*(R-L),Y=y=>B-(transform(y,logY)-y0)/(y1-y0)*(B-T);
  text(L,21,opt.yLabel+(logY?' · log₁₀':''),'start',{fill:'#e2efff','font-weight':600});
  for(let i=0;i<=5;i++){
   const y=B-(B-T)*i/5;line(L,y,R,y,{'stroke-dasharray':i?'3 5':'none'});
   text(L-8,y+4,fmt(+inverse(y0+(y1-y0)*i/5,logY).toPrecision(3)),'end');
  }
  const ticks=small?2:Math.min(6,Math.floor((R-L)/112));
  for(let i=0;i<=ticks;i++){
   const x=L+(R-L)*i/ticks,v=inverse(x0+(x1-x0)*i/ticks,logX);
   let s=opt.date?new Date(v).toISOString().slice(0,x1-x0<160*86400000?10:7):fmt(v);
   text(x,B+22,s,i===0?'start':i===ticks?'end':'middle');
  }
  text((L+R)/2,H-13,opt.xLabel+(logX?' · log₁₀':''),'middle',{fill:'#e2efff'});
  const best=opt.pareto?frontier(rows):[];
  if(best.length>1)node(svg,'polyline',{points:best.map(d=>X(d.x)+','+Y(d.y)).join(' '),fill:'none',stroke:'#efbd76','stroke-width':2,'stroke-dasharray':'6 6'});
  const used=[];
  rows.forEach((r,i)=>{
   let x=X(r.x),y=Y(r.y),color=r.color;
   if(r.low!=null&&r.high!=null){
    line(x,Y(r.low),x,Y(r.high),{stroke:color,'stroke-width':2,opacity:.75});
    for(let h of [r.low,r.high])line(x-5,Y(h),x+5,Y(h),{stroke:color});
   }
   const g=node(svg,'g',{tabindex:0,role:'button','aria-label':r.tip});
   node(g,'title',{},r.tip);
   if(best.includes(r))node(g,'circle',{cx:x,cy:y,r:12,stroke:'#efbd76',fill:'none','stroke-width':2});
   node(g,'circle',{cx:x,cy:y,r:7,fill:color,stroke:'#071123','stroke-width':2});
   node(g,'circle',{cx:x,cy:y,r:13,fill:'transparent','pointer-events':'all'});
   const show=()=>opt.pick(r);
   for(let ev of ['focus','pointerenter','click'])g.addEventListener(ev,show);
   g.onkeydown=e=>{if(['Enter',' '].includes(e.key)){e.preventDefault();show()}};
   const short=small||rows.length>8;
   const title=short?String(r.id):r.id+' · '+fmt(r.y);
   let tx=x+(x>(R+L)/2?-16:16),ty=y-12;
   while(used.some(([a,b])=>Math.abs(a-tx)<(short?19:84)&&Math.abs(b-ty)<16))ty+=17;
   if(ty<B+5){
    used.push([tx,ty]);text(tx,ty,title,x>(R+L)/2?'end':'start',{fill:color,'font-weight':'bold','pointer-events':'none'});
   }
  });
  return svg;
 }
 async function png(svg,lines){
  const img=new Image(),uri=URL.createObjectURL(new Blob([new XMLSerializer().serializeToString(svg)],{type:'image/svg+xml'}));
  try{
   img.src=uri;await img.decode();
   const w=Math.max(img.width,1050),c=document.createElement('canvas');
   c.width=w*2;c.height=(img.height+112+lines.length*23)*2;
   const ctx=c.getContext('2d');ctx.scale(2,2);ctx.fillStyle='#0c1626';ctx.fillRect(0,0,c.width,c.height);
   ctx.drawImage(img,(w-img.width)/2,65);ctx.font='bold 21px Arial';ctx.fillStyle='#f0f3f8';ctx.fillText(lines[0],22,38,w-44);
   ctx.font='16px Arial';lines.slice(1).forEach((s,i)=>{ctx.fillStyle=i?'#c8ddf4':'#f6c687';ctx.fillText(s,22,img.height+92+i*23,w-44)});
   return await new Promise(resolve=>c.toBlob(resolve,'image/png'));
  }finally{URL.revokeObjectURL(uri)}
 }
 return {draw,frontier,png,fmt};
})();
