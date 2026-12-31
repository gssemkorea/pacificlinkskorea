// Product information, screen & A4. Prices are read directly from the home-page catalogue.
const reader=at('detail');
const branchReader=document.body.dataset.entry==='branch';
const applyChoice=at('applyChoice');
const drafts=new Map();
let currentId='', currentOption=0, returnHash='#top';
function saveRoute(hash){
  try{if(location.hash!==hash)history.replaceState(null,'',hash)}catch{}
}
reader.addEventListener('close',()=>{if(!reader.open&&!branchReader)saveRoute(returnHash)});
const modalCard=$('.clubCard',reader),cardScroll=$('.cardScroll',reader);
const miniProduct=at('miniProduct'),variant=at('variant');
// Keep the selects as the catalogue model. Both controls share one in-card list.
const cardOptions=at('cardOptions');
let picker=null;
function closePicker(){
  if(!picker)return;
  picker.trigger.setAttribute('aria-expanded','false');
  picker.trigger.removeAttribute('aria-activedescendant');
  cardOptions.hidden=true;
  picker=null;
}
function highlightChoice(index){
  const node=cardOptions.children[index];
  if(!node)return;
  $('.active',cardOptions)?.classList.remove('active');
  node.classList.add('active');
  picker.index=index;
  picker.trigger.setAttribute('aria-activedescendant',node.id);
  if(node.offsetTop<cardOptions.scrollTop)cardOptions.scrollTop=node.offsetTop;
  else if(node.offsetTop+node.offsetHeight>cardOptions.scrollTop+cardOptions.clientHeight)
    cardOptions.scrollTop=node.offsetTop+node.offsetHeight-cardOptions.clientHeight;
}
function commitChoice(index){
  const {select,trigger}=picker;
  closePicker();
  if(select.selectedIndex!==index){
    select.selectedIndex=index;
    select.dispatchEvent(new Event('change',{bubbles:true}));
  }
  trigger.focus({preventScroll:true});
}
function openPicker(select,trigger){
  closePicker();
  picker={select,trigger};
  cardOptions.setAttribute('aria-label',select.getAttribute('aria-label'));
  cardOptions.classList.toggle('paired',select.length>4);
  cardOptions.replaceChildren(...Array.from(select.options,(option,i)=>{
    const row=document.createElement('div');
    row.id='cardChoice-'+i;
    row.setAttribute('role','option');
    row.setAttribute('aria-selected',option.selected);
    row.dataset.value=option.value;
    row.textContent=option.text;
    if(option.selected)row.insertAdjacentHTML('beforeend',icon('check'));
    return row;
  }));
  const edge=modalCard.getBoundingClientRect().top;
  const limit=$('.inlineActions',modalCard).getBoundingClientRect().top-edge-10;
  const top=Math.max(10,Math.min(trigger.getBoundingClientRect().bottom-edge+8,limit-148));
  cardOptions.style.top=top+'px';
  cardOptions.style.maxHeight=Math.max(48,limit-top)+'px';
  cardOptions.hidden=false;
  trigger.setAttribute('aria-expanded','true');
  highlightChoice(select.selectedIndex);
}
function cardPicker(select){
  const button=document.createElement('button');
  button.type='button';
  button.className='cardTrigger';
  button.setAttribute('role','combobox');
  button.setAttribute('aria-controls','cardOptions');
  button.setAttribute('aria-expanded','false');
  select.tabIndex=-1;
  select.setAttribute('aria-hidden','true');
  select.parentElement.append(button);
  button.onclick=()=>picker?.trigger===button?closePicker():openPicker(select,button);
  button.onblur=closePicker;
  button.onkeydown=e=>{
    const key=e.key;
    if(key==='Escape'&&picker){
      e.preventDefault();
      closePicker();
    }else if(['ArrowDown','ArrowUp','ArrowLeft','ArrowRight','Home','End'].includes(key)){
      e.preventDefault();
      if(!picker)openPicker(select,button);
      const columns=getComputedStyle(cardOptions).gridTemplateColumns.split(' ').length;
      const steps={ArrowDown:columns,ArrowUp:-columns,ArrowLeft:-1,ArrowRight:1};
      highlightChoice(key==='Home'?0:key==='End'?select.length-1:picker.index+steps[key]);
    }else if(picker&&(key==='Enter'||key===' ')){
      e.preventDefault();
      commitChoice(picker.index);
    }
  };
  return button;
}
const productTrigger=cardPicker(miniProduct),planTrigger=cardPicker(variant);
cardOptions.onmousedown=e=>e.preventDefault();
cardOptions.onclick=e=>{
  const row=e.target.closest('[role="option"]');
  if(row&&picker)commitChoice([...cardOptions.children].indexOf(row));
};
reader.addEventListener('pointerdown',e=>{
  if(picker&&!cardOptions.contains(e.target)&&e.target!==picker.trigger)closePicker();
});
reader.addEventListener('close',closePicker);
window.addEventListener('resize',closePicker);
cardScroll.addEventListener('scroll',closePicker,{passive:true});
$('.guideCover',reader).append(at('plkArt').content.cloneNode(true));
const backToChoice=at('backToChoice');
function updateScroll(){
  modalCard.classList.toggle('scrolledCard',cardScroll.scrollTop>4);
  backToChoice.hidden=cardScroll.scrollTop<at('planPick').offsetHeight+90;
  modalCard.classList.toggle('moreBelow',cardScroll.scrollTop+cardScroll.clientHeight<cardScroll.scrollHeight-4);
}
backToChoice.onclick=()=>{
  cardScroll.scrollTop=0;
  productTrigger.focus({preventScroll:true});
};
cardScroll.addEventListener('scroll',updateScroll,{passive:true});
new ResizeObserver(updateScroll).observe(cardScroll);
const cardExtras=$('.cardExtras',reader);
cardExtras?.addEventListener('toggle',updateScroll);
const inlineMode=matchMedia('screen and (max-width:767px)');
function linkProductPage(id,index){
  const links=$$('[data-product-link="'+id+'"]');
  if(at('guidePage'))links.push(at('guidePage'));
  for(const link of links){
    const url=new URL(link.href);
    url.searchParams.set('plan',id+'/'+(index+1));
    link.href=url.href;
  }
}
function renderPlan(p,i){
  currentOption=i;
  linkProductPage(p.id,i);
  if(applyChoice)drafts.set(p.id,i);
  else{
    storedPlans.set(p.id,i);
    linkJoinPlan(p.id,i);
  }
  if(!branchReader){
    if(inlineMode.matches)renderInline(p,i);
    saveRoute('#'+p.id+(i?'/'+(i+1):''));
  }
  variant.selectedIndex=i;
  productTrigger.setAttribute('aria-label','상품 선택, '+p.name);
  planTrigger.setAttribute('aria-label','가입 구성, '+p.options[i][0]);
  for(const [part,html] of Object.entries(clubContent(p,i))){
    $('.'+part,modalCard).innerHTML=html;
  }
  at('planDetails').innerHTML=otherPrices(p,i,false)+finePrint(p,i);
  at('paper').innerHTML=paperPage(p,i);
  at('planStatus').textContent=planSummary(p,i);
  $('span',backToChoice).textContent=p.name+' · '+p.options[i][0];
  if(reader.open)requestAnimationFrame(updateScroll);
}
function detail(id){
  const pos=items.findIndex(p=>p.id===id);
  if(pos<0)return;
  const p=items[pos];
  if(inlineMode.matches&&!reader.open&&document.body.dataset.entry==='home'){
    $('dialog[open]')?.close();
    renderInline(p,storedPlans.get(id)??0);
    linkJoinPlan(id,storedPlans.get(id)??0);
    visitProducts('0',id);
    return;
  }
  if(!reader.open)drafts.clear();
  if(!reader.open&&!branchReader)returnHash=location.hash&&!items.some(row=>location.hash.split('/')[0]==='#'+row.id)?location.hash:'#top';
  const other=$('dialog[open]:not(#detail)');
  if(other)other.close();
  currentId=id;
  miniProduct.value=id;
  modalCard.dataset.club=id;
  $('.clubPhoto',modalCard).src=productPhoto(p);
  at('guideTitle').textContent=p.name;
  const multiple=p.options.length>1;
  variant.replaceChildren(...p.options.map(([name],i)=>new Option(name,i)));
  variant.parentElement.hidden=!multiple;
  at('onlyPlan').hidden=multiple;
  at('onlyPlan').textContent=multiple?'':p.options[0][0];
  if(cardExtras){
    at('extraLabel').textContent=multiple?'구성별 가격과 이용 전 확인 사항':'이용 전 확인 사항';
    cardExtras.open=false;
  }
  at('guideSource').href='https://www.pacificlinks.co.kr/membership/product#'+id;
  renderPlan(p,drafts.get(id)??storedPlans.get(id)??0);
  if(!reader.open)openBox('detail');
  cardScroll.scrollTop=0;
  updateScroll();
}
miniProduct.onchange=()=>detail(miniProduct.value);
variant.onchange=()=>renderPlan(items.find(p=>p.id===currentId),variant.selectedIndex);
reader.addEventListener('click',e=>{
  const button=e.target.closest('[data-plan]');
  if(!button)return;
  renderPlan(items.find(p=>p.id===currentId),Number(button.dataset.plan));
  if(cardExtras)cardExtras.open=false;
  cardScroll.scrollTop=0;
  planTrigger.focus({preventScroll:true});
});
at('doPrint').onclick=()=>window.print();
at('askSide').onclick=()=>inquiry(currentId,currentOption);
