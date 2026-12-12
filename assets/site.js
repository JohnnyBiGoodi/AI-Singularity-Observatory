for(const area of document.querySelectorAll('section.filter')){
 const fields=[...area.querySelectorAll('input,select')], rows=[...area.querySelectorAll('article')];
 function update(){
 for(const row of rows)row.hidden=fields.some(f=>{
 let v=f.value.toLowerCase().trim(),d=row.dataset;
 return v && (f.name==='q'?!row.textContent.toLowerCase().includes(v):f.name==='from'?d.date<v:f.name==='to'?d.date>v:d[f.name]?.toLowerCase()!==v)
 });
 area.querySelector('output').hidden=rows.some(r=>!r.hidden);
 }
 area.oninput=update;
 area.querySelector('button').onclick=()=>{fields.forEach(f=>f.selectedIndex!==undefined?f.selectedIndex=0:f.value='');update()};
 update()
}
