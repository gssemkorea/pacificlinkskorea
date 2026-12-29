// Product information, screen & A4. Prices are read directly from the home-page catalogue.
const reader=at('detail'), storedPlans=new Map();
let currentId='', currentOption=0, returnHash='#top';
function saveRoute(hash){
  try{if(location.hash!==hash)history.replaceState(null,'',hash)}catch{}
}
reader.addEventListener('close',()=>{if(!reader.open)saveRoute(returnHash)});
at('guideSkip').onclick=()=>{at('heroSlot').focus();reader.scrollTop=0};
const feeText=n=>(Number(n.replaceAll(',',''))*10000).toLocaleString('ko-KR')+'원';
const feeCaption=(p,i)=>p.id==='wgl-699'&&i===1?' × 12개월':p.id==='life-50'&&i===2?' (프로모션)':'';
function cover(p,i) {
  const plan=p.conditions[i];
  const title=p.name;
  const [,n]=plan.rounds.match(/(\d+)(회)/)||[];
  const headline=n?'<small>연</small> <b>'+n+'</b><small>회</small>':'<b>5</b><small>년</small>';
  const phrase=({'life-30':'평생 이용 · 해외 5회 추가','life-50':'평생 이용 · 해외 10회 추가','premium-expire':plan.term+' · 4인 정산 그린피 면제','premium-gold':'국내 48회 · 해외 12회','refund-5':'만기 시 입회금 전액 반환','refund-30':'만기 시 보증금 1억원 반환','lotus-valley':'태국 골프 · 숙박 · 조식 포함','wgl-699':'3년 이용 · 그린피 50% 지원'})[p.id];
  return '<div class="guideCover"><div class="coverCopy"><div class="coverTag">PLK &nbsp; / &nbsp; '+p.en+'</div><h2>'+title+'</h2><div class="coverLine"><span>'+headline+'</span><strong>'+phrase+'</strong></div></div>'+at('plkArt').innerHTML+'</div>';
}
function pair(p,i){
  const opt=p.options[i],plan=p.conditions[i],annual=opt[2];
  const block=(type, label, value, help)=>'<div class="feeCell"><div class="feeLabel">'+icon(type)+label+'</div><strong>'+value+'</strong><span>'+help+'</span></div>';
  const extended=p.id==='wgl-699'&&i===1;
  return '<div class="fees">'+block('wallet',plan.label+feeCaption(p,i),money(opt[1]),feeText(opt[1])+(extended?' · 총 708만원':''))+
    (annual?block('coins','연회비',money(annual),feeText(annual)+(p.id==='refund-5'?' · 부가세 별도':'')):block(p.id==='lotus-valley'?'gift':'flag',p.id==='lotus-valley'?'포함 혜택':'그린피',plan.alt,p.id==='lotus-valley'?'그린피 포함':p.id==='premium-gold'?'국내 주중 기준':p.id==='premium-expire'?'정산 그린피 기준':'연간 20회'))+'</div>';
}
function specRows(p,i){
  return '<dl class="guideSpecs">'+p.conditions[i].lines.map(([sym,title,v,hint])=>'<div class="specRow'+(sym==='switch'&&p.id==='refund-5'?' alternate':'')+'"><dt>'+icon(sym)+title+'</dt><dd><strong>'+v+'</strong>'+(hint?'<span>'+hint+'</span>':'')+'</dd></div>').join('')+'</dl>';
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
function finePrint(p,i){
  return '<div class="guideNotes"><h3>이용 전 확인 사항</h3><ul>'+p.conditions[i].notes.map(v=>'<li>'+v+'</li>').join('')+'</ul></div>';
}
function paperPage(p,i=0){
  const date=p.date+' 기준 · '+p.tax;
  return '<article class="sheet" data-product="'+p.id+'">'+at('paperHeader').innerHTML+cover(p,i)+
  '<div class="paperChoice"><b>'+p.name+' &nbsp; / &nbsp; '+p.options[i][0]+'</b><span>'+date+'</span></div>'+
  pair(p,i)+specRows(p,i)+otherPrices(p,i,true)+finePrint(p,i)+
  '<div class="paperEnd"><b>퍼시픽링스 코리아 수도권지사 &nbsp; · &nbsp; 강현식 지사장</b><a href="tel:01047342000">'+icon('phone')+' 010-4734-2000</a></div></article>';
}
function renderPlan(p,i){
  currentOption=i;storedPlans.set(p.id,i);
  saveRoute('#'+p.id+(i?'/'+(i+1):''));
  const v=at('variant');
  if(v)v.selectedIndex=i;
  for(const tab of $$('#planPick [data-plan]'))tab.setAttribute('aria-pressed',String(+tab.dataset.plan===i));
  at('heroSlot').innerHTML=cover(p,i);
  at('sheetBody').innerHTML=pair(p,i)+specRows(p,i)+otherPrices(p,i,false)+finePrint(p,i)+
    '<a class="sourceLink" href="https://www.pacificlinks.co.kr/membership/product#'+p.id+'" target="_blank" rel="noopener">본사 상품 안내에서 원문 보기 '+icon('diag')+'</a>';
  at('paper').innerHTML=paperPage(p,i);
  at('planStatus').textContent=[p.name,p.options[i][0],money(p.options[i][1]),p.conditions[i].rounds].join(', ');
}
function detail(id){
  const pos=items.findIndex(p=>p.id===id);
  if(pos<0)return;
  const p=items[pos];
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
  at('planPick').innerHTML='<strong>가입 구성</strong>'+html+'<small>'+p.date+' 기준 · '+p.tax+'</small><span role="status" id="planStatus"></span>';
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
