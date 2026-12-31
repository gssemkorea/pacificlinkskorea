function updateComparison(){
  for(const row of $$('#compare tbody tr')){
    const id=$('[data-detail]',row).dataset.detail;
    const p=items.find(p=>p.id===id),i=storedPlans.get(id)??0;
    const [name,fee,annual]=p.options[i],plan=p.conditions?.[i];
    const term=plan?.term||p.term;
    const rounds=id==='lotus-valley'?p.rounds:plan?.rounds||p.rounds;
    const price=id==='wgl-699'&&i?'월 '+money(fee)+' × 12개월':money(fee);
    const values=[term,rounds,name,price,annual?money(annual):'미표기',p.benefit];
    $('.comparePlan',row).textContent=name;
    values.forEach((value,j)=>row.cells[j+1].textContent=value);
  }
}
function setCompare(col){
  selectBtn('[data-column]',document.querySelector('[data-column="'+col+'"]'));
  document.querySelectorAll('.tableWrap tr').forEach(row=>Array.from(row.cells).forEach((c,n)=>{
    c.hidden=col!=='all'&&n!==0&&n+1!==Number(col);
  }));
  $('.tableWrap').classList.toggle('single',col!=='all');
  $('.tableWrap').scrollLeft=0;
}
