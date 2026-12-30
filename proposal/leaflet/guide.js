// Product information, screen & A4. Prices are read directly from the home-page catalogue.
const reader=at('detail');
let currentId='', currentOption=0, returnHash='#top';
function saveRoute(hash){
  try{if(location.hash!==hash)history.replaceState(null,'',hash)}catch{}
}
reader.addEventListener('close',()=>{if(!reader.open)saveRoute(returnHash)});
at('guideSkip').onclick=()=>{at('heroSlot').focus();reader.scrollTop=0};
const feeText=n=>(Number(n.replaceAll(',',''))*10000).toLocaleString('ko-KR')+'원';
const clubSymbols={
  life:'event_available',wallet:'account_balance_wallet',coins:'payments',date:'hourglass_top',flag:'golf_course',
  ball:'sports_golf',rounds:'calendar_month',switch:'published_with_changes',users:'groups',
  sheet:'manage_accounts',pin:'location_on',globe:'public',user:'person_check',gift:'redeem'
};
function clubIcon(key,label){
  const specialised={'양도·양수':'handshake','입회금 구성':'savings','납부 방법':'credit_card','포함 혜택':'redeem'};
  return '<i class="clubIcon" aria-hidden="true">'+(specialised[label]||clubSymbols[key])+'</i>';
}
function clubContent(p,i){
  const [name,fee,annual]=p.options[i],plan=p.conditions[i];
  const phrase={
    'life-30':'평생 이용 · 해외 5회 추가','life-50':'평생 이용 · 해외 10회 추가',
    'premium-expire':plan.term+' · 4인 정산 그린피 면제','premium-gold':'국내 48회 · 해외 12회',
    'refund-5':'만기 시 입회금 전액 반환','refund-30':'만기 시 보증금 1억원 반환',
    'lotus-valley':'골프 · 숙박 · 조식 포함','wgl-699':'3년 이용 · 그린피 50% 지원'
  }[p.id];
  const headline=p.id==='lotus-valley'?'태국 · 5년':(p.id==='refund-5'&&i?'올그린 ':'')+plan.rounds;
  const choice=p.id==='life-50'&&i===2?'법인 · 프로모션':p.id==='refund-5'?'':p.id==='premium-expire'?name.split(' · ')[0]:name;
  const amount=(key,label,n)=>'<div class="feeCell"><div class="feeLabel">'+clubIcon(key,label)+label+'</div>'+
    '<div class="clubPrice"><span>'+feeText(n)+'</span><strong>'+money(n)+'</strong></div></div>';
  const rows=plan.lines.map(([key,label,value,hint])=>{
    const glyph=clubIcon(key==='date'&&p.id.startsWith('life-')?'life':key,label);
    const title=label==='명의개서'?'명의 변경':label==='변경 선택'?'선택 사항':label;
    return '<div class="specRow"><dt>'+glyph+title+'</dt><dd><strong>'+value+'</strong>'+
      (hint?'<span>'+hint+'</span>':'')+'</dd></div>';
  }).join('');
  return {
    clubSummary:'<b>'+headline+'</b><span>'+phrase+'</span>',
    fees:amount('wallet',plan.label,fee)+(annual?amount('coins','연회비',annual):''),
    guideSpecs:rows,
    clubFoot:'<b>수도권지사'+(choice?'　·　'+choice:'')+'</b><span>'+p.tax.replace('VAT','부가세')+'</span>'
  };
}
function clubCard(p,i){
  const image=$('.productPhoto',at('p-'+p.id)).src;
  const content=clubContent(p,i);
  return '<div class="clubFrame"><article class="clubCard" data-club="'+p.id+'">'+
    '<div class="guideCover"><img class="clubPhoto" alt="" src="'+image+'">'+
    '<div class="clubCopy"><img class="clubBrand" src="'+$('.footlogo img').src+'" alt="퍼시픽링스 코리아">'+
    '<h2>'+p.name+'</h2><div class="clubSummary">'+content.clubSummary+'</div></div>'+at('plkArt').innerHTML+'</div>'+
    '<div class="fees">'+content.fees+'</div>'+
    '<dl class="guideSpecs">'+content.guideSpecs+'</dl>'+
    '<div class="clubFoot">'+content.clubFoot+'</div>'+
    '</article></div>';
}
function otherPrices(p,i,paper){
  if(p.options.length===1)return '';
  let rows='';
  const tag=paper?'div':'button';
  const optCell=(j,label,price,extra='')=>'<'+tag+' class="rate'+(j===i?' chosen':'')+'" '+(paper?'':'data-plan="'+j+'" aria-label="'+p.options[j][0]+' '+price+' 선택" aria-pressed="'+(j===i)+'"')+'><span>'+label+'</span><b>'+price+'</b>'+ (extra?'<small>'+extra+'</small>':'')+'</'+tag+'>';
  if(p.id==='premium-expire'){
    rows='<div class="rateRow rateLabels"><span>권역 · 기간</span><span>연 30회</span><span>연 50회</span></div>';
    for(let k=0;k<p.options.length;k+=2){
      rows+='<div class="rateRow"><span>'+p.options[k][0].split(' · ')[0]+'</span>'+[k,k+1].map(j=>optCell(j,'',money(p.options[j][1]))).join('')+'</div>';
    }
  }else{
    rows=p.options.map(([name,fee,a,d],k)=>{
      let caption=a?'연회비 '+money(a):d;
      if(p.id.startsWith('life'))caption+=' · '+d;
      if(p.id==='refund-30')caption+=' · 소멸 '+d.split('소멸 입회금 ')[1];
      if(p.id==='refund-5')caption+=' · '+d.replace(' 혜택','');
      if(p.id==='wgl-699')caption=k?'12개월 · 총 708만원':'총 699만원';
      return optCell(k,name,(p.id==='wgl-699'&&k?'월 ':'')+money(fee),caption)
    }).join('');
  }
  return '<section class="morePrices"><h3>가입 구성별 '+(p.id==='lotus-valley'?'회원가':p.id==='refund-30'?'총 입회금':p.id==='refund-5'?'입회금':'입회비')+'<small>'+p.tax+'</small></h3><div class="rateTable">'+rows+'</div></section>';
}
function noteList(p,i){
  return '<ul>'+p.conditions[i].notes.map(v=>'<li>'+v+'</li>').join('')+'</ul>';
}
function finePrint(p,i){
  return '<div class="guideNotes"><h3>이용 전 확인 사항</h3>'+noteList(p,i)+'</div>';
}

// Keep the printable reader and the scrolling catalogue on the same plan data.
const inlineMode=matchMedia('screen and (max-width:767px)');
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
function linkJoinPlan(id,index){
  for(const link of $$('a[data-join],a[href*="membership/join"]')){
    const url=new URL(link.href);
    url.searchParams.set('plan',id+'/'+(index+1));
    link.href=url.href;
  }
}
const guideJump=$('.guideJump'),jumpProduct=at('jumpProduct');
const panels=$$('.inlineGuide');
jumpProduct.onchange=()=>visitProducts('0',jumpProduct.value);
function renderInline(p,i){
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
function paperPage(p,i=0){
  return '<article class="sheet" data-product="'+p.id+'">'+clubCard(p,i)+
  otherPrices(p,i,true)+finePrint(p,i)+
  '<div class="paperEnd"><b>퍼시픽링스 코리아 수도권지사 &nbsp; · &nbsp; 강현식 지사장</b><a href="tel:01047342000">'+icon('phone')+' 010-4734-2000</a></div></article>';
}
function planSummary(p,i){
  return [p.name,p.options[i][0],money(p.options[i][1]),p.conditions[i].rounds].join(', ');
}
function renderPlan(p,i){
  currentOption=i;storedPlans.set(p.id,i);
  linkJoinPlan(p.id,i);
  if(inlineMode.matches)renderInline(p,i);
  saveRoute('#'+p.id+(i?'/'+(i+1):''));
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
  if(inlineMode.matches&&!reader.open&&document.body.dataset.entry==='home'){
    $('dialog[open]')?.close();
    renderInline(p,storedPlans.get(id)??0);
    linkJoinPlan(id,storedPlans.get(id)??0);
    visitProducts('0',id);
    return;
  }
  if(!reader.open)returnHash=location.hash&&!items.some(row=>location.hash.split('/')[0]==='#'+row.id)?location.hash:'#top';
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
  if(!reader.open)openBox('detail');
  if(jumpFromEnd)at('heroSlot').focus({preventScroll:true});
  reader.scrollTop=0;
}
at('miniProduct').onchange=e=>detail(e.target.value);
reader.addEventListener('click',e=>{
  const b=e.target.closest('[data-plan]');
  if(!b)return;
  const fromList=b.closest('.morePrices');
  renderPlan(items.find(p=>p.id===currentId),+b.dataset.plan);
  if(fromList){
    reader.scrollTop=0;
    (at('variant')||$('#planPick [aria-pressed=true]')).focus({preventScroll:true});
  }
});
at('doPrint').onclick=()=>window.print();
at('askSide').onclick=at('askMobile').onclick=()=>inquiry(currentId,currentOption);
at('toList').onclick=()=>{returnHash='#products';reader.close();chooseGroup('0');at('products').scrollIntoView({behavior:'instant'})};
at('toHome').onclick=()=>{returnHash='#top';reader.close();window.scrollTo({top:0,behavior:'instant'})};
