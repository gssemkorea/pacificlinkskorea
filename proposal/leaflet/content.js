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
function productPhoto(p){
  return branchReader?$('option[value="'+p.id+'"]',miniProduct).dataset.photo:$('.productPhoto',at('p-'+p.id)).src;
}
function clubCard(p,i){
  const image=productPhoto(p);
  const content=clubContent(p,i);
  return '<div class="clubFrame"><article class="clubCard" data-club="'+p.id+'">'+
    '<div class="guideCover"><img class="clubPhoto" alt="" src="'+image+'">'+
    '<div class="clubCopy"><img class="clubBrand" src="'+(at('plkArt').dataset.brand||$('.footlogo img').src)+'" alt="퍼시픽링스 코리아">'+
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
function linkJoinPlan(id,index){
  for(const link of $$('a[data-join],a[href*="membership/join"]')){
    const url=new URL(link.href);
    url.searchParams.set('plan',id+'/'+(index+1));
    link.href=url.href;
  }
}
function paperPage(p,i=0){
  return '<article class="sheet" data-product="'+p.id+'">'+clubCard(p,i)+
  otherPrices(p,i,true)+finePrint(p,i)+
  '<div class="paperEnd"><b>퍼시픽링스 코리아 수도권지사 &nbsp; · &nbsp; 강현식 지사장</b><a href="tel:01047342000">'+icon('phone')+' 010-4734-2000</a></div></article>';
}
function planSummary(p,i){
  return [p.name,p.options[i][0],money(p.options[i][1]),p.conditions[i].rounds].join(', ');
}
