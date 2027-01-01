const branch=document.body.dataset.page;
const smooth=!matchMedia('(prefers-reduced-motion: reduce)').matches;
at('closeNotice').onclick=()=>at('notice').hidden=true;
const sectionKey=$('.crumb a:nth-of-type(2)').hash.slice(1);
for(const link of $$('.desktop>div>a'))link.classList.toggle('active',link.dataset.groupKey===sectionKey);
const navLinks=$$('.branchNav a[href^="#"]');
let ticking=false;
const lastReading=at('prepare')||$('main > section:nth-last-of-type(2)');
function refreshPage(){
  ticking=false;
  document.body.classList.toggle('scrolled',scrollY>30);
  // Keep floating controls off the price, fields, and primary actions.
  document.body.classList.toggle('showTools',lastReading.getBoundingClientRect().bottom<innerHeight-95);
  document.body.classList.toggle('ending',at('contact').getBoundingClientRect().top<innerHeight*.9);
  if(!navLinks.length)return;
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
  for(const node of $$('.process li,.services article,.caseGrid button,.destination,.regionGrid,.prepGrid,.questions,.storyGrid article,.newsEntry,.brandStory,.locationGrid article,.corpSplit,.corpCards>a,.eras details')){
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
  let suffix='',text='8개 상품 살펴보기';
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
  const inline=inlineMode.matches,expanded=inline&&!at('joinInline').hidden;
  if(inline){
    back.removeAttribute('aria-haspopup');
    back.setAttribute('aria-controls','joinInline');
    back.setAttribute('aria-expanded',String(expanded));
  }else{
    back.removeAttribute('aria-controls');
    back.removeAttribute('aria-expanded');
    back.setAttribute('aria-haspopup','dialog');
  }
  back.firstChild.nodeValue=(expanded?p.name+' 상세 조건 접기':text)+' ';
  if(expanded)at('joinInline').innerHTML=clubCard(p,i)+
    '<a class="sourceLink" href="https://www.pacificlinks.co.kr/membership/product#'+p.id+'" target="_blank" rel="noopener">상품 안내 원문 '+icon('diag')+'</a>';
  const next=new URL(location.href);
  if(suffix)next.searchParams.set('plan',suffix);else next.searchParams.delete('plan');
  if(next.href!==location.href)history.replaceState(null,'',next);
}
function loadProduct(index=0){
  const p=selectedProduct();
  at('joinOptionLabel').hidden=!p;
  if(!p)at('joinInline').hidden=true;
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
  applyChoice.onclick=()=>{
    product.value=currentId;
    loadProduct(currentOption);
    reader.close();
    at('joinResult').scrollIntoView({block:'nearest'});
  };
  at('returnProduct').onclick=()=>{
    if(!inlineMode.matches){detail(product.value||items[0].id);return}
    if(!product.value){product.value=items[0].id;loadProduct()}
    const panel=at('joinInline');
    panel.hidden=!panel.hidden;
    showPrice();
    if(!panel.hidden)at('returnProduct').scrollIntoView({block:'start'});
  };
  inlineMode.addEventListener('change',()=>{
    at('joinInline').hidden=true;
    showPrice();
  });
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
  if(branch==='networks')return '안녕하세요, 강현식 지사장님. 수도권지사 방문 상담 일정을 정하고 싶습니다.';
  const title=$('.branchTitle h1').textContent;
  const details=product?[$('[data-type][aria-pressed=true]').dataset.type+' 입회 준비']:answers();
  if(branch==='press'){
    const article=$('.newsEntry[open] h3');
    if(article)details.push('관심 소식 · '+article.textContent);
  }
  return '안녕하세요, 강현식 지사장님. '+title+' 상담을 요청드립니다.'+(details.length?'\n'+details.join('\n'):'');
}
function branchInquiry(){
  const p=selectedProduct();
  if(p)inquiry(p.id,option.selectedIndex);
  else inquiry(branch==='sports' ? '' : 'branch');
}
at('prepare')?.addEventListener('input',refreshSummary);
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
  const map=$('.regionMap');
  const pins=$$('[data-map]',map);
  const zones=$$('[data-zone]',map);
  function region(name){
    const choice=pins.find(el=>el.dataset.map===name);
    if(!choice)return;
    selectBtn('[data-map]',choice);
    for(const zone of zones)zone.classList.toggle('selected',zone.dataset.zone===name);
    at('regionArea').textContent=choice.dataset.area;
    at('regionTitle').textContent=name+' 라운드';
    at('regionText').textContent=choice.dataset.hint;
    at('selectedRegion').value=name;
    refreshSummary();
  }
  for(const node of [...pins,...zones]){
    const name=node.dataset.map||node.dataset.zone;
    node.onclick=()=>region(name);
    const pair=[pins.find(b=>b.dataset.map===name),zones.find(z=>z.dataset.zone===name)];
    node.onpointerenter=()=>pair.forEach(el=>el.classList.add('highlight'));
    node.onpointerleave=()=>pair.forEach(el=>el.classList.remove('highlight'));
  }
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

if(branch==='lounge'){
  for(const link of $$('[data-studio]'))link.addEventListener('click',()=>{
    at('studioChoice').value=link.dataset.studio;
    refreshSummary();
  });
}
if(branch==='press'){
  function followArticle(){
    const post=at(location.hash.slice(1));
    if(!post?.classList.contains('newsEntry'))return;
    post.open=true;
    requestAnimationFrame(()=>post.scrollIntoView({block:'start',behavior:'instant'}));
  }
  document.fonts.ready.then(followArticle);
  addEventListener('hashchange',followArticle);
  for(const post of $$('.newsEntry'))post.addEventListener('toggle',()=>{
    if(!post.open){
      if(location.hash==='#'+post.id)history.replaceState(null,'','#'+post.closest('section').id);
      return;
    }
    if(location.hash==='#'+post.id)return;
    history.replaceState(null,'','#'+post.id);
    if(post.getBoundingClientRect().top<$('.branchNav').getBoundingClientRect().bottom)post.scrollIntoView();
  });
}
