const branch=document.body.dataset.page;
const homeLink=$('.logo').getAttribute('href');
const smooth=!matchMedia('(prefers-reduced-motion: reduce)').matches;
function detail(id){
  if(items.some(p=>p.id===id))location.href=homeLink+'#'+id;
}
at('closeNotice').onclick=()=>at('notice').hidden=true;
const parent=$('.crumb a:nth-of-type(2)').hash;
for(const link of $$('.desktop>div>a'))link.classList.toggle('active',link.hash===parent);
const navLinks=$$('.branchNav a');
let ticking=false;
function refreshPage(){
  ticking=false;
  document.body.classList.toggle('scrolled',scrollY>30);
  // Keep floating controls off the price, fields, and primary actions.
  document.body.classList.toggle('showTools',at('prepare').getBoundingClientRect().bottom<innerHeight-95);
  document.body.classList.toggle('ending',at('contact').getBoundingClientRect().top<innerHeight*.9);
  const edge=$('.branchNav').getBoundingClientRect().bottom+48;
  let current=navLinks[0];
  for(const a of navLinks)if($(a.hash).getBoundingClientRect().top<=edge)current=a;
  if(!current.hasAttribute('aria-current')){
    for(const a of navLinks)a.removeAttribute('aria-current');
    current.setAttribute('aria-current','location');
  }
}
function queueRefresh(){if(!ticking){ticking=true;requestAnimationFrame(refreshPage)}}
addEventListener('scroll',queueRefresh,{passive:true});
addEventListener('resize',queueRefresh);
refreshPage();
if(smooth && 'IntersectionObserver' in window){
  const reveal=new IntersectionObserver(entries=>{
    for(const {target,isIntersecting} of entries)if(isIntersecting){
      target.classList.add('arrived');
      reveal.unobserve(target);
    }
  },{threshold:.02});
  for(const node of $$('.process li,.services article,.caseGrid button,.destination,.regionGrid,.prepGrid,.questions')){
    if(node.getBoundingClientRect().top>innerHeight)reveal.observe(node);
  }
}

const product=at('joinProduct'),option=at('joinOption');
function selectedProduct(){return items.find(p=>p.id===product?.value)}
function joinChecklist(type){
  selectBtn('[data-type]',$('[data-type="'+type+'"]'));
  const tips=type==='법인'?
    ['법인 계약 담당자와 기명 이용자 지정','임직원 이용과 접대 시 위임 범위 확인','법인 명의 계약에 필요한 서류 확인']:
    ['본인과 동반자의 이용 빈도 정리','주말 라운드와 해외 이용 횟수 확인','본인 확인과 입회에 필요한 서류 확인'];
  at('checkItems').replaceChildren(...tips.map(t=>{const li=document.createElement('li');li.textContent=t;return li}));
}
function showPrice(){
  const p=selectedProduct(),i=option.selectedIndex;
  let suffix='',text='8개 상품 비교하기';
  if(p){
    const [name,fee,annual]=p.options[i],plan=p.conditions[i];
    storedPlans.set(p.id,i);
    const cost=p.id==='wgl-699'&&i?money(fee)+' × 12개월':money(fee);
    const lines=[[plan.label,cost],['연회비',annual?money(annual):''],['이용 기간',plan.term],['이용 조건',p.id==='lotus-valley'?p.benefit:plan.rounds]];
    at('joinResult').innerHTML=lines.filter(row=>row[1]).map(([k,v])=>'<div><span>'+k+'</span><b>'+v+'</b></div>').join('')+'<small>'+p.tax+'</small>';
    suffix=p.id+'/'+(i+1);
    text=p.name+' 상세 조건 보기';
    if(name==='법인'||name==='개인')joinChecklist(name);
  }else{
    at('joinResult').textContent='자주 가는 지역과 평소 라운드 횟수만 알려주셔도 상담할 수 있습니다.';
  }
  const back=at('returnProduct');
  back.href=homeLink+'#'+(suffix||'products');
  back.firstChild.nodeValue=text+' ';
  const next=new URL(location.href);
  if(suffix)next.searchParams.set('plan',suffix);else next.searchParams.delete('plan');
  if(next.href!==location.href)history.replaceState(null,'',next);
}
function loadProduct(index=0){
  const p=selectedProduct();
  at('joinOptionLabel').hidden=!p;
  option.replaceChildren();
  if(p){
    p.options.forEach(([name],i)=>option.add(new Option(name,i)));
    option.selectedIndex=p.options[index]?index:0;
  }
  showPrice();
}
if(product){
  const [id,n]=(new URLSearchParams(location.search).get('plan')||'').split('/');
  if(items.some(p=>p.id===id))product.value=id;
  joinChecklist('개인');
  loadProduct(Number(n)-1);
  product.onchange=()=>loadProduct(storedPlans.get(product.value)??0);
  option.onchange=showPrice;
  for(const button of $$('[data-type]'))button.onclick=()=>{
    const type=button.dataset.type;
    const index=selectedProduct()?.options.findIndex(([name])=>name===type);
    if(index>=0){option.selectedIndex=index;showPrice()}
    else joinChecklist(type);
  };
}

const fields=$$('[data-answer]');
function answers(){
  const lines=fields.filter(el=>el.value.trim()).map(el=>el.dataset.answer+' · '+el.value.trim());
  const services=$$('.extras input:checked').map(el=>el.value);
  if(services.length)lines.push('필요한 서비스 · '+services.join(', '));
  return lines;
}
function refreshSummary(){
  if(at('requestSummary'))at('requestSummary').textContent=answers().join('\n')||'아직 정하지 않은 항목은 비워 두셔도 됩니다.';
}
function branchMessage(){
  const title=$('.branchTitle h1').textContent;
  const details=product?[$('[data-type][aria-pressed=true]').dataset.type+' 입회 준비']:answers();
  return '안녕하세요, 강현식 지사장님. '+title+' 상담을 요청드립니다.'+(details.length?'\n'+details.join('\n'):'');
}
function branchInquiry(){
  const p=selectedProduct();
  if(p)inquiry(p.id,option.selectedIndex);
  else inquiry('branch');
}
at('prepare').addEventListener('input',refreshSummary);
if(branch==='concierge'){
  function changePurpose(){
    const active=$$('[data-purpose]').find(el=>el.dataset.purpose===at('purpose').value);
    selectBtn('[data-purpose]',active);
    const wanted=active?active.dataset.services.split(','):[];
    for(const box of $$('.extras input'))box.checked=wanted.includes(box.value);
    refreshSummary();
  }
  at('purpose').onchange=changePurpose;
  for(const btn of $$('[data-purpose]'))btn.onclick=()=>{
    at('purpose').value=btn.dataset.purpose;
    changePurpose();
    at('prepare').scrollIntoView();
  };
}
if(branch==='korea'){
  function region(name){
    const choice=$$('[data-region]').find(el=>el.dataset.region===name);
    selectBtn('[data-region]',choice);
    selectBtn('[data-map]',$$('[data-map]').find(el=>el.dataset.map===name));
    at('regionArea').textContent=choice.dataset.area;
    at('regionTitle').textContent=name+' 라운드';
    at('regionText').textContent=choice.dataset.hint;
    at('selectedRegion').value=name;
    refreshSummary();
  }
  for(const b of $$('[data-map],[data-region]'))b.onclick=()=>region(b.dataset.map||b.dataset.region);
  at('selectedRegion').onchange=e=>region(e.target.value);
  region(at('selectedRegion').value);
}
const places=$$('.destination');
if(places.length){
  const list=at('destination');
  for(const place of places)list.add(new Option(place.dataset.name,place.dataset.name));
  function pickPlace(place,move=false){
    const data=place.dataset;
    list.value=data.name;
    for(const el of places)el.setAttribute('aria-current',String(el===place));
    at('placeImg').src=$('img',place).src;
    at('placeName').textContent=data.name;
    at('placeSub').textContent=data.sub;
    at('placeInfo').textContent=data.info;
    refreshSummary();
    if(move){
      at('placeDetail').focus({preventScroll:true});
      at('placeDetail').scrollIntoView({behavior:smooth?'smooth':'instant'});
    }
  }
  function followHash(){
    const chosen=places.find(el=>el.hash===location.hash);
    if(chosen)pickPlace(chosen,true);
    else if(!location.hash)pickPlace(places[0]);
  }
  for(const el of places)el.addEventListener('click',e=>{
    if(el.hash===location.hash){e.preventDefault();pickPlace(el,true)}
  });
  list.onchange=()=>{
    const place=places[list.selectedIndex];
    pickPlace(place);
    history.replaceState(null,'',place.hash);
  };
  addEventListener('hashchange',followHash);
  pickPlace(places[0]);
  document.fonts.ready.then(followHash);
}
refreshSummary();
