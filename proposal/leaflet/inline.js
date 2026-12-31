if(window.frameElement?.id==='site'&&location.href==='about:srcdoc'){
  root.classList.add('phonePreview');
  const thumb=document.createElement('span');
  thumb.className='frameThumb';
  thumb.setAttribute('aria-hidden','true');
  document.body.append(thumb);
  let idle;
  addEventListener('scroll',()=>{
    if(!inlineMode.matches||root.scrollHeight<=innerHeight)return;
    const track=innerHeight-8;
    const height=Math.max(30,track*innerHeight/root.scrollHeight);
    const progress=clamp(scrollY/(root.scrollHeight-innerHeight));
    thumb.style.height=height+'px';
    thumb.style.transform='translateY('+(4+(track-height)*progress)+'px)';
    thumb.classList.add('scrolling');
    clearTimeout(idle);
    idle=setTimeout(()=>thumb.classList.remove('scrolling'),650);
  },{passive:true});
}
const guideGroups=$('.guideGroups');
const guideJump=$('.guideJump'),jumpProduct=at('jumpProduct');
const panels=$$('.inlineGuide');
jumpProduct.onchange=()=>visitProducts('0',jumpProduct.value);
function renderInline(p,i){
  linkProductPage(p.id,i);
  const panel=at('guide-'+p.id);
  if(panel.dataset.index===String(i))return;
  panel.dataset.index=i;
  const select=$('select',panel);
  if(select)select.selectedIndex=i;
  const card=$('.clubCard',panel);
  if(!card){
    $('.inlineTable',panel).innerHTML=clubCard(p,i);
    $('.clubCopy',panel).append($('.inlinePick',panel));
    $('.clubCard',panel).append($('.inlineActions',panel));
    return;
  }
  // Keep the focused select and the photo in place when the plan changes.
  for(const [part,html] of Object.entries(clubContent(p,i))){
    $('.'+part,card).innerHTML=html;
  }
}
function markGroup(){
  if(at('products').hidden)return;
  const bounds=guideJump.getBoundingClientRect();
  document.body.classList.toggle('inGuides',bounds.top<innerHeight-56&&bounds.bottom>at('header').offsetHeight);
  const edge=bounds.bottom+24;
  let active=panels[0];
  for(const panel of panels){
    if(panel.getBoundingClientRect().top>edge)break;
    active=panel;
  }
  const id=active.id.slice(6);
  if(jumpProduct.value!==id)jumpProduct.value=id;
  const group=guideGroups.children[Number(active.dataset.group)-1];
  if(group.hasAttribute('aria-current'))return;
  for(const b of guideGroups.children)b.removeAttribute('aria-current');
  group.setAttribute('aria-current','location');
}
function syncGuides(){
  at('products').classList.toggle('showGuides',inlineMode.matches);
  if(!inlineMode.matches){
    removeEventListener('scroll',markGroup);
    document.body.classList.remove('inGuides');
    return;
  }
  for(const p of items)renderInline(p,storedPlans.get(p.id)??0);
  markGroup();
  addEventListener('scroll',markGroup,{passive:true});
}
for(const p of items){
  const panel=at('guide-'+p.id);
  const select=$('select',panel);
  if(select)select.onchange=()=>{
    const i=select.selectedIndex;
    storedPlans.set(p.id,i);
    linkJoinPlan(p.id,i);
    renderInline(p,i);
    $('.inlineStatus',panel).textContent=planSummary(p,i);
    if(location.hash.split('/')[0]==='#'+p.id)saveRoute('#'+p.id+(i?'/'+(i+1):''));
  };
  $('.inlineContact',panel).onclick=()=>inquiry(p.id,storedPlans.get(p.id)??0);
}
inlineMode.addEventListener('change',syncGuides);
syncGuides();
