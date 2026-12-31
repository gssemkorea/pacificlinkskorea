// Full-page reader. Keep the product and membership plan in the shareable URL.
const reader=at('detail'),miniProduct=at('miniProduct'),branchReader=true;
let currentId='',currentOption=0;
at('guideSkip').onclick=()=>{at('heroSlot').focus();window.scrollTo(0,0)};
function branchInquiry(){inquiry(currentId,currentOption)}
at('compare').addEventListener('click',e=>{
  const button=e.target.closest('[data-column]');
  if(button)setCompare(button.dataset.column);
});
function renderPlan(p,i){
  currentOption=i;storedPlans.set(p.id,i);
  linkJoinPlan(p.id,i);
  const url=new URL(location.href);
  url.searchParams.set('plan',p.id+'/'+(i+1));
  url.hash='';
  history.replaceState(null,'',url);
  document.title=p.name+' · '+p.options[i][0]+' | 퍼시픽링스 코리아 수도권지사';
  const v=at('variant');
  if(v)v.selectedIndex=i;
  for(const tab of $$('#planPick [data-plan]'))tab.setAttribute('aria-pressed',String(+tab.dataset.plan===i));
  at('sheetBody').innerHTML=clubCard(p,i);
  at('planDetails').innerHTML=otherPrices(p,i,false)+finePrint(p,i)+
    '<a class="sourceLink" href="https://www.pacificlinks.co.kr/membership/product#'+p.id+'" target="_blank" rel="noopener">상품 안내 원문 보기 '+icon('diag')+'</a>';
  at('paper').innerHTML=paperPage(p,i);
  at('planStatus').textContent=planSummary(p,i);
}
function detail(id){
  const pos=items.findIndex(p=>p.id===id);
  if(pos<0)return;
  const p=items[pos];
  const jumpFromEnd=!!document.activeElement.closest('.guideEnd');
  const other=$('dialog[open]:not(#detail)');
  if(other)other.close();
  currentId=id;
  for(const tab of $$('.guideNav button'))tab.setAttribute('aria-current',String(tab.dataset.detail===id));
  at('miniProduct').value=id;
  const opts=p.options;
  let html=opts.length>3?'<select id="variant" name="variant" aria-label="가입 구성">'+opts.map(([name])=>'<option>'+name+'</option>').join('')+'</select>':
    opts.length===1?'<b>'+opts[0][3]+'</b>':'<div class="segments" role="group" aria-label="가입 구성">'+opts.map(([name],k)=>'<button data-plan="'+k+'">'+name+'</button>').join('')+'</div>';
  at('planPick').innerHTML='<strong>가입 구성</strong>'+html+'<small>'+p.tax+'</small><span role="status" id="planStatus"></span>';
  if(at('variant'))at('variant').onchange=e=>renderPlan(p,e.target.selectedIndex);
  renderPlan(p,storedPlans.get(id)??0);
  for(const [key,dir] of [['prevProduct',-1],['nextProduct',1]]){
    const q=items[(pos+dir+items.length)%items.length];
    at(key).dataset.detail=q.id;
    $('span',at(key)).textContent=q.name;
  }
  if(jumpFromEnd)at('heroSlot').focus({preventScroll:true});
  window.scrollTo({top:0,behavior:'instant'});
}
at('miniProduct').onchange=e=>detail(e.target.value);
reader.addEventListener('click',e=>{
  const b=e.target.closest('[data-plan]');
  if(!b)return;
  const fromList=b.closest('.morePrices');
  renderPlan(items.find(p=>p.id===currentId),+b.dataset.plan);
  if(fromList){
    window.scrollTo({top:0,behavior:'instant'});
    (at('variant')||$('#planPick [aria-pressed=true]')).focus({preventScroll:true});
  }
});
at('doPrint').onclick=()=>window.print();
at('askSide').onclick=at('askMobile').onclick=()=>inquiry(currentId,currentOption);

const [id,n]=(new URLSearchParams(location.search).get('plan')||location.hash.slice(1)).split('/');
const initial=items.find(p=>p.id===id)||items[0];
if(initial.id===id&&initial.options[Number(n)-1])storedPlans.set(id,Number(n)-1);
detail(initial.id);
