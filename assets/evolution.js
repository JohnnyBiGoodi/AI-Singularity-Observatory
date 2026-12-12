'use strict';
(()=>{
 const $=id=>document.getElementById(id),plot=window.OrbitPlot;
 const data=JSON.parse($('points').textContent),hidden=new Set();
 const palette=['#91d4ff','#f9c378','#7ce1ca','#d2b2ff','#ffa0ae','#a3b9ff'];
 const modes={
  bench:'Результат по поколениям',code:'Программирование',math:'Математика',horizon:'Горизонт P50',
  cost:'Результат и затраты',speed:'Результат и время',parameters:'Параметры моделей',context:'Контекстное окно',
  floor:'Минимальная цена результата',rank:'Места в рейтинге',energy:'Энергоэффективность',access:'Открытые и закрытые веса',effort:'Режимы рассуждения',radar:'Профиль по дисциплинам'
 };
 const missing={floor:'Для динамики нужны минимум два среза одной методики с одинаковой валютой и порогом качества. Сейчас доступен один срез на тест.',rank:'Есть отдельные места в рейтинге. Для динамики нужны повторные снимки того же рейтинга.',energy:'Нет сопоставимых измерений энергии на задачу с указанием оборудования и нагрузки.',access:'У сравнимых моделей пока нет обеих групп с проверенным статусом доступности весов.',effort:'Нет пар одной версии модели с разными режимами усилий и одинаковыми остальными условиями.',radar:'Не утверждены общие нормировки дисциплин. Проценты Pass@1 и точного совпадения имеют разный смысл.'};
 const node=(tag,text)=>{const el=document.createElement(tag);if(text!=null)el.textContent=text;return el};
 const anchor=(href,text)=>{const a=node('a',text);a.href=href;a.target='_blank';a.rel='noopener';return a};
 const mode=()=>$('mode').value;
 function options(id,entries,selected){
  $(id).replaceChildren(...entries.map(([k,v])=>new Option(v,k)));
  if(entries.some(e=>e[0]===selected))$(id).value=selected;
 }
 const distinct=a=>[...new Set(a)];
 const group=(a,key)=>{const out=new Map();for(const r of a){let k=key(r);if(!out.has(k))out.set(k,[]);out.get(k).push(r)}return out};
 const company=r=>r.company||r.organization;
 const unit={percent:'%',minutes:'мин',seconds:'с',usd_per_task:'USD / задачу',billion:'млрд',k_tokens:'K токенов'};
 let zoom=1,groups=[],visible=[],svg,lines,config;
 function series(m){
  const cost=m==='cost',speed=m==='speed',pair=cost||speed;
  const allowed=r=>{
   if(m==='horizon')return r.benchmark==='METR Horizon'&&r.unit==='minutes'&&r.benchmark_version.includes('P50');
   if(m==='parameters')return r.unit==='billion';
   if(m==='context')return r.unit==='k_tokens';
   if(pair)return !!r.benchmark_version&&!!r.harness&&!!r.methodology&&((r.unit==='percent'&&r.direction==='higher')||(r.unit===(cost?'usd_per_task':'seconds')&&r.direction==='lower'));
   if(r.unit!=='percent'||!r.benchmark_version||!r.release_date)return false;
   if(m==='code')return /HumanEval|Terminal-Bench|SWE-bench/.test(r.benchmark);
   if(m==='math')return /MATH|FrontierMath|GSM8K/.test(r.benchmark);
   return m==='bench';
  };
  const output=[];
  for(const list of group(data.filter(allowed),r=>m==="context"?JSON.stringify([r.benchmark,r.benchmark_version,r.methodology,r.unit]):JSON.stringify([r.benchmark,r.benchmark_version,r.methodology,r.conditions,r.harness,r.source_url,r.source_date,r.measured_date,r.observed_date,r.source_type,r.effort||null])).values()){
   const first=list[0],rows=[];
   for(const entries of group(list,r=>JSON.stringify([company(r),r.model_version,r.release_date])).values()){
    const score=entries.find(r=>r.unit==='percent')||entries[0];
    if(pair&&(entries.length!==2||score.unit!=='percent'))continue;
    if(!pair&&entries.length!==1)continue;
    const other=pair?entries.find(r=>r.unit!=='percent'):null;
    if(pair&&!other)continue;
    const x=pair?Number(other.score):Date.parse(score.release_date),y=Number(score.score);
    if(Number.isFinite(x)&&Number.isFinite(y))rows.push({...score,x,y,other});
   }
   if(rows.length<2)continue;
   let label=first.benchmark+' · '+first.benchmark_version;
   if(first.harness)label+=' · '+first.harness;
   output.push({label,rows:rows.sort((a,b)=>a.x-b.x),first});
  }
  const order={bench:'HumanEval',code:'HumanEval',math:'MATH',speed:'Terminal-Bench',cost:'Terminal-Bench',horizon:'METR Horizon',parameters:'Параметры'};
  return output.sort((a,b)=>Number(b.first.benchmark===order[m])-Number(a.first.benchmark===order[m])||b.rows.length-a.rows.length);
 }
 function resetSuite(){
  hidden.clear();zoom=1;
  $('from').value=$('to').value='';
  const rows=groups[+$('suite').value]?.rows||[];
  const firms=distinct(rows.map(company));
  options('company',[['','Все компании'],...firms.map(c=>[c,c])]);
  $('log').checked=mode()==='horizon';
  $('legend').replaceChildren();
  rows.forEach((r,i)=>{
   r.id=i+1;r.color=palette[i%palette.length];
   const b=node('button',r.id+' · '+r.model_version);
   b.style.color=r.color;b.setAttribute('aria-pressed','true');
   b.onclick=()=>{if(hidden.has(i))hidden.delete(i);else hidden.add(i);b.setAttribute('aria-pressed',String(!hidden.has(i)));render()};
   $('legend').append(b);
  });
  render();
 }
 function switchMode(){
  groups=series(mode());
  options('suite',groups.length?groups.map((g,i)=>[String(i),g.label]):[['','Нет совместимых серий']]);
  $('suite').disabled=!groups.length;resetSuite();
 }
 const day=r=>r.release_date||r.measured_date||r.source_date;
 function download(blob,ext){
  const a=anchor(URL.createObjectURL(blob),'');a.download='Observatory-'+mode()+'.'+ext;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000);
 }
 const pretty=(v,u)=>plot.fmt(+v)+' '+unit[u];
 const nameOf=r=>r.source_url.includes('2601.02663')?'S. Ghoshal & A. Al-Bustami':r.source_url.includes('2407.01502')?'S. Kapoor et al.':r.organization;
 function details(r){
  $('hint').replaceChildren(document.createTextNode(r.tip+' · '),anchor(r.source_url,'Источник ↗'));
 }
 function table(rows,best){
  const t=node('table'),header=t.createTHead().insertRow(),body=t.createTBody();
  for(const label of ['Модель','Результат','Затраты / время','Компания','Выпуск','Тест','Публикация','В архиве','Рейтинг','Условия','Источник'])header.append(node('th',label));
  for(const r of rows){
   const tr=body.insertRow(),btn=node('button',r.id+' · '+r.model_version);btn.onclick=()=>details(r);
   tr.insertCell().append(btn);
   const interval=r.low!=null?' ['+r.low+'–'+r.high+']':'';
   const cells=[pretty(r.y,r.unit)+interval,r.other?pretty(r.x,r.other.unit)+(best.includes(r)?' ◆':''):'—',company(r),r.release_date,r.measured_date,r.source_date,r.observed_date,r.rank,r.methodology+' · '+r.conditions+(r.suite_cost?' Счёт за набор $'+r.suite_cost:'')+(r.architecture?' · '+r.architecture:'')];
   for(const v of cells){const td=tr.insertCell();td.textContent=v||'—';if(String(v).length>44)td.className='wrap'}
   tr.insertCell().append(anchor(r.source_url,nameOf(r)+' ↗'));
  }
  $('table').replaceChildren(t);
 }
 function render(){
  const m=mode(),g=groups[+$('suite').value],pair=['cost','speed'].includes(m);
  const horizon=m==='horizon';
  const labelX=pair?(m==='cost'?'USD на задачу':'Секунд на задачу'):'Дата выпуска модели';
  const baseRows=g?.rows||[];
  visible=baseRows.filter((r,i)=>!hidden.has(i)&&(!$('company').value||company(r)===$('company').value)&&(!$('from').value||day(r)>=$('from').value)&&(!$('to').value||day(r)<=$('to').value));
  $('caption').textContent='OBSERVATORY / '+modes[m];
  $('headline').textContent=g?.label||'Недостаточно данных';
  $('logLabel').hidden=!pair&&!horizon;
  $('zoom').textContent=Math.round(100*zoom)+'%';
  $('minus').disabled=zoom<=1;$('plus').disabled=zoom>=3;
  $('count').textContent='Показано '+visible.length+' из '+baseRows.length;
  $('from').parentElement.firstChild.textContent=pair?'С даты теста¹':'Выпуск от';
  $('to').parentElement.firstChild.textContent=pair?'До¹':'Выпуск до';
  $('png').disabled=$('csv').disabled=true;
  $('plot').replaceChildren();$('credit').replaceChildren();$('table').replaceChildren();
  $('method').textContent=pair?'¹ Если день теста неизвестен, фильтр использует дату публикации. ◆ — граница Парето среди выбранных точек. Пунктир служит ориентиром.':'Ось X показывает выпуск модели, а не день теста. Даты измерения и публикации приведены в таблице. Прочерк означает отсутствие сведений.';
  if(!g){$('hint').textContent=missing[m]||'Для этой методики пока нет двух сопоставимых измерений.';$('method').textContent='Измените вид анализа или откройте архив бенчмарков.';return}
  if(!visible.length){$('hint').textContent='Нет точек в выбранном диапазоне. Проверьте даты и включённые модели.';return}
  const r=visible[0],best=pair?plot.frontier(visible):[];
  const credit=m==='context'?'Спецификации разработчиков':nameOf(r)+' · '+r.source_date+(r.license?' · '+r.license:'');
  const labelY=horizon?'Горизонт P50, мин':m==='parameters'?'Параметры, млрд':m==='context'?'Контекст, K токенов':'Результат, %';
  for(const v of visible)v.tip=v.model_version+' · '+(pair?pretty(v.x,v.other.unit):v.release_date)+' · '+pretty(v.y,v.unit)+(v.low!=null?' ['+v.low+'–'+v.high+']':'')+(best.includes(v)?' ◆ Парето':'')+' · '+v.conditions;
  table(visible,best);details(r);
  $('method').textContent+=' '+r.methodology+'. '+r.conditions+(horizon?' Отрезки показывают интервалы METR. Минуты относятся к человеческому труду. Срез от 29 января не отражает коррекцию METR от 3 марта 2026.':'');
  if(m==='context')$('credit').append('Источники · ',...visible.flatMap(v=>[anchor(v.source_url,v.model_version+' ↗'),'  ']));else $('credit').append('Источник · ',anchor(r.source_url,credit+' ↗'));
  if(r.license)$('credit').append(' · ',anchor('https://creativecommons.org/licenses/by/4.0/','Лицензия'));
  $('csv').disabled=!visible.every(v=>canShare(v)&&(!v.other||canShare(v.other)));
  if($('csv').disabled)$('credit').append(' · CSV недоступен без подтверждённой лицензии.');
  if(visible.length<2){$('hint').append(' Для сравнения включите ещё одну модель.');return}
  if(!pair&&distinct(visible.map(v=>v.x)).length<2){$('hint').textContent='Есть только одна дата выпуска. Данные показаны в таблице.';return}
  const log=$('log').checked&&(pair||horizon);
  config={zoom,log,date:!pair,percent:r.unit==='percent',pareto:pair,xLabel:labelX,yLabel:labelY,title:g.label,pick:details};
  try{svg=plot.draw($('plot'),visible,config)}
  catch(error){$('hint').textContent=error.message;return}
  lines=['AI Singularity Observatory  /  '+g.label,m==='context'?credit:credit+'   ·   '+r.source_url,...visible.map(v=>v.id+'   '+v.model_version+'   '+(pair?pretty(v.x,v.other.unit):v.release_date)+'   /   '+pretty(v.y,v.unit)+(v.low!=null?' ['+v.low+'–'+v.high+']':'')+(best.includes(v)?'   ◆ Парето':'')+(m==='context'?' · '+v.source_url:'')),r.conditions];
  $('png').disabled=false;
 }
 function canShare(r){
  return r.license==='CC BY 4.0'&&['https://metr.org/blog/2026-01-29-time-horizon-1-1/','https://arxiv.org/html/2601.02663v1'].includes(r.source_url);
 }
 $('png').onclick=async()=>{try{const host=node('div');host.style.cssText='position:fixed;left:-2000px;top:0;width:1080px';document.body.append(host);
  const figure=plot.draw(host,visible,{...config,zoom:1});host.remove();download(await plot.png(figure,lines),'png')}catch(e){$('hint').textContent='Ошибка сохранения PNG. Уменьшите масштаб.'}};
 $('csv').onclick=()=>{
  const rows=visible.flatMap(r=>r.other?[r,r.other]:[r]);if(!rows.length||!rows.every(canShare))return;
  const keys='measurement_id model_version company benchmark benchmark_version harness release_date measured_date source_date observed_date score unit low high methodology conditions source_url license'.split(' ');
  const quote=v=>'"'+String(v??'').replace(/^[\s]*[=+@-]/,"'$&").replaceAll('"','""')+'"';
  const matrix=[keys.concat('credit','license_url','changes'),...rows.map(r=>keys.map(k=>r[k]).concat(nameOf(r),'https://creativecommons.org/licenses/by/4.0/','Selection; translated labels'))];
  download(new Blob(['\ufeff'+matrix.map(line=>line.map(quote).join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'}),'csv');
 };
 options('mode',Object.entries(modes),$('lab').dataset.mode);
 $('mode').onchange=switchMode;$('suite').onchange=resetSuite;$('reset').onclick=resetSuite;
 for(const id of ['company','from','to','log'])$(id).onchange=render;
 for(const [id,n] of [['minus',-.5],['plus',.5]])$(id).onclick=()=>{zoom=Math.max(1,Math.min(3,zoom+n));render()};
 window.addEventListener('resize',render);switchMode();
})();
