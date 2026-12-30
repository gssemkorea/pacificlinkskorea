'use strict';
const $=(q,el=document)=>el.querySelector(q), $$=(q,el=document)=>Array.from(el.querySelectorAll(q));
const items=JSON.parse($('#products-data').textContent);
const icon = name=>'<svg class="ic" aria-hidden="true"><use href="#ic-'+name+'"></use></svg>';
const at = id => document.getElementById(id);
const selectBtn=(query,selected)=> $$(query).forEach(b=>b.setAttribute('aria-pressed',String(b===selected)));
const money=n=>{
  const x=Number(n.replaceAll(',',''));
  return [(x>=10000?Math.floor(x/10000)+'억':''),x%10000?(x%10000).toLocaleString('ko-KR')+'만':''].filter(Boolean).join(' ')+'원';
};
const me=at('video'),hero=at('hero'),stage=at('cinema'),movie=at('movie'),controls=at('controls'),mobile=matchMedia('(max-width:860px),(max-height:560px)'),reduced=matchMedia('(prefers-reduced-motion:reduce)');
const source=$('#movieData');
const movieSrc=source?source.textContent.trim():(mobile.matches?me.dataset.sd:me.dataset.hd);
me.src=movieSrc;
if(source) source.remove();
const filmVideo=at('filmVideo'),filmPlay=at('filmPlay'),filmError=at('filmError');
function showFilmPoster(failed){
  const focused=document.activeElement===filmVideo;
  filmVideo.hidden=true;
  filmPlay.hidden=false;
  filmError.hidden=!failed;
  document.body.classList.remove('watchingFilm');
  if(focused)filmPlay.focus({preventScroll:true});
}
filmPlay.onclick=async()=>{
  me.pause();
  filmError.hidden=true;
  filmPlay.hidden=true;
  filmVideo.hidden=false;
  // Assign the same local source only on demand, including the portable edition.
  if(!filmVideo.hasAttribute('src')||filmVideo.error)filmVideo.src=movieSrc;
  const rect=filmVideo.getBoundingClientRect();
  if(rect.top<at('header').offsetHeight||rect.bottom>innerHeight)
    filmVideo.scrollIntoView({block:'center',behavior:'instant'});
  filmVideo.focus({preventScroll:true});
  try{await filmVideo.play()}
  catch(err){if(err.name!=='AbortError')showFilmPoster(true)}
};
filmVideo.onplay=()=>{me.pause();document.body.classList.add('watchingFilm')};
filmVideo.onended=()=>showFilmPoster(false);
filmVideo.onerror=()=>showFilmPoster(true);
new IntersectionObserver(([entry])=>{
  if(!entry.isIntersecting){
    filmVideo.pause();
    document.body.classList.remove('watchingFilm');
  }else if(!filmVideo.hidden)document.body.classList.add('watchingFilm');
}).observe(at('filmMedia'));
let stopped=false,started=false,playingRequest=false,active=true, movieFailed=false;
function mediaState(){
  const playing=!me.paused&&!me.ended;
  $('#play').hidden=playing||movieFailed;
  $('#pause').innerHTML=icon(playing?'pause':'play')+'<span>'+(playing?'일시정지':'재생')+'</span>';
  $('#sound').setAttribute('aria-pressed',String(!me.muted));
  $('#sound span').textContent=me.muted?'소리 켜기':'소리 끄기';
  requestAnimationFrame(drawHero);
}
async function startMovie(){
  if(playingRequest||movieFailed||!active||document.hidden||stopped)return;
  playingRequest=true;
  try{await me.play();started=true;}catch(err){mediaState();}
  finally{playingRequest=false;}
}
function toggleMovie(){
  if(me.paused){stopped=false;active=true;startMovie();}
  else{stopped=true;me.pause();}
}
$('#pause').onclick=$('#play').onclick=toggleMovie;
$('#sound').onclick=()=>{me.muted=!me.muted;if(!me.muted&&me.paused)toggleMovie();mediaState()};
me.addEventListener('error',()=>{movieFailed=true;controls.hidden=true;$('#movieFallback').hidden=false;mediaState()});
['playing','pause','volumechange'].forEach(ev=>me.addEventListener(ev,mediaState));
function visibility(){
  const blocked=document.hidden||$('dialog[open]');
  if(blocked)filmVideo.pause();
  if(!active||blocked||!filmVideo.paused)me.pause();
  else if(started||!reduced.matches)startMovie();
}
new IntersectionObserver(([e])=>{active=e.isIntersecting;visibility()},{threshold:0.01}).observe(movie);
// A jump to the top can make the hero visible before the film observer pauses playback.
filmVideo.addEventListener('pause',visibility);
document.addEventListener('visibilitychange',visibility);
mediaState();
let layout,scheduled=false;
const root=document.documentElement,clamp=x=>Math.max(0,Math.min(x,1));
function measure(){
  root.style.setProperty('--top',($('#notice').offsetHeight+$('.utility').offsetHeight)+'px');
  if(mobile.matches){
    layout=null;
    movie.removeAttribute('style');controls.removeAttribute('style');
    $('.firstCopy').inert=false;
  }else{
    const W=stage.clientWidth,H=stage.clientHeight;
    const startW=Math.min(W-48,(H-84)*16/9);
    const contentW=Math.min(W-2*Math.max(24,Math.min(64,W*.04)),1320);
    const tx=Math.min(500,Math.max(340,.36*contentW));
    const endW=Math.min(contentW-tx-Math.max(32,.035*contentW),(H-120)*16/9);
    layout={startW,endW,left:(W-startW)/2,right:(W+contentW)/2-endW,top:Math.max(12,(H-64-startW*9/16)/2),bottom:(H-endW*9/16)/2-14};
    movie.style.width=startW+'px';
    stage.style.setProperty('--cx',layout.left+'px');stage.style.setProperty('--tw',tx+'px');stage.style.setProperty('--tx',(W-contentW)/2+'px');
  }
  update();
}
function drawHero(){
  if(!layout)return;
  const g=layout, progress=clamp((($('#header').offsetHeight-hero.getBoundingClientRect().top)/Math.max(1,hero.offsetHeight-stage.offsetHeight)-.12)/.72);
  const t=reduced.matches?1:progress<.5?2*progress*progress:1-2*(1-progress)**2;
  const blend=(a,b)=>a+(b-a)*t;
  const x=blend(g.left,g.right),y=blend(g.top,g.bottom),width=blend(g.startW,g.endW);
  movie.style.transform='translate3d('+x+'px,'+y+'px,0) scale('+width/g.startW+')';
  movie.style.borderRadius=16*t*g.startW/width+'px';
  controls.style.transform='translate3d('+(x+(width-controls.offsetWidth)*(1-t))+'px,'+(y+width*9/16+12)+'px,0)';
  stage.style.setProperty('--p',t);stage.style.setProperty('--txt',clamp((t-.45)/.45));
  $('.firstCopy').inert=t<.55;$('.cue').inert=t>.34;
}
const deskLinks=$$('.desktop>div>a');
const targets=deskLinks.map(a=>$(a.hash));
function update(){
  scheduled=false;
  drawHero();
  const shown=at('stats').getBoundingClientRect().bottom<innerHeight*.58;
  const listing=at('products').getBoundingClientRect();
  document.body.classList.toggle('readingProducts',listing.top<innerHeight-32&&listing.bottom>innerHeight-100);
  document.body.classList.toggle('managerVisible',hero.getBoundingClientRect().bottom<130&&at('manager').getBoundingClientRect().bottom>160);
  document.body.classList.toggle('scrolled',scrollY>30);
  document.body.classList.toggle('showTools',shown);
  document.body.classList.toggle('ending',at('contact').getBoundingClientRect().top<innerHeight*.89);
  targets.forEach((target,i)=>{const rect=target.getBoundingClientRect();deskLinks[i].classList.toggle('active',rect.top<160&&rect.bottom>160)});
}
function queue(){if(!scheduled){scheduled=true;requestAnimationFrame(update)}}
addEventListener('scroll',queue,{passive:true});
addEventListener('resize',measure);document.fonts.ready.then(measure);
at('closeNotice').onclick=()=>{at('notice').hidden=true;measure()};
measure();

function openBox(key){
  const prev=$('dialog[open]');
  if(prev)prev.close();
  const dlg=at(key);
  if(key==='compare')setCompare(innerWidth<925?'5':'all');
  dlg.showModal();dlg.scrollTop=0;
  visibility();
}
for(const dlg of $$('dialog')){
   dlg.addEventListener('close',visibility);
   dlg.addEventListener('click',e=>{if(e.target!==dlg)return;const box=dlg.getBoundingClientRect();if(e.clientX<box.x||e.clientX>box.right||e.clientY<box.y||e.clientY>box.bottom)dlg.close()});
}
function chooseGroup(number){
  selectBtn('[data-filter]', $('[data-filter="'+number+'"]'));
  $$('.product').forEach(card=>card.hidden=number!=='0'&&card.dataset.group!==number);
  queue();
}
function visitProducts(group,id){
  const list=$('.inlineGuides');
  if(list && list.offsetWidth){
    const target=id?at('guide-'+id):$('.inlineGuide[data-group="'+group+'"]',list);
    (target||at('products')).scrollIntoView();
    return;
  }
  chooseGroup(group);
  (id?at('p-'+id):at('products')).scrollIntoView();
}
function setCompare(col){
  selectBtn('[data-column]',document.querySelector('[data-column="'+col+'"]'));
  document.querySelectorAll('.tableWrap tr').forEach(row=>Array.from(row.cells).forEach((c,n)=>{
    c.hidden=col!=='all'&&n!==0&&n+1!==Number(col)&&!(innerWidth>=620&&n===3);
  }));
  $('.tableWrap').classList.toggle('single',col!=='all');
  $('.tableWrap').scrollLeft=0;
}
function detail(id){
  const p=items.find(p=>p.id===id);
  if(!p)return;
  at('detailName').textContent=p.name;
  const options=p.options.map((o,i)=>'<option value="'+i+'">'+o[0]+'</option>').join('');
  at('detailBody').innerHTML='<div class="detailTag">'+p.term+' 이용 · '+p.rounds+' · '+p.benefit+'</div>'+
    '<label>가입 구성<select id="variant">'+options+'</select></label><div id="amount" class="detailPrice" aria-live="polite"></div>'+
    '<ul class="specs">'+p.points.map(t=>'<li>'+icon('check')+t+'</li>').join('')+'</ul><p class="detailDesc">'+p.desc+'</p>'+
    '<p class="note">'+p.tax+'</p><div class="actions center"><button class="btn primary" id="fromProduct">이 상품 상담 '+icon('arrow')+'</button>'+
    '<a class="textlink" href="https://www.pacificlinks.co.kr/membership/product#'+p.id+'" target="_blank" rel="noopener">상품 상세 조건 '+icon('diag')+'</a></div>';
  const v=at('variant');
  function updateOption(){
    const [label,a,b,c]=p.options[v.selectedIndex],monthly=id==='wgl-699'&&v.selectedIndex===1;
    at('amount').innerHTML='<p>'+(monthly?'월 납부액':p.category===3?'총 입회금':p.category===4?'회원가':'입회비')+'</p><strong>'+money(a)+(monthly?' × 12개월':'')+'</strong><small>'+c+'</small>'+(b?'<b>연회비 '+money(b)+'</b>':'');
  }
  v.onchange=updateOption;updateOption();
  at('fromProduct').onclick=()=>inquiry(id,v.selectedIndex);
  openBox('detail');
}
const interest=at('interest'),pick=at('pick'),msg=at('message');
let eventName='';
function writeMessage(){
  const name=interest.selectedOptions[0].text;
  const caption=interest.value==='event'&&eventName?eventName:name;
  const v=pick.selectedOptions[0]?' ('+pick.selectedOptions[0].text+')':'';
  msg.value='안녕하세요, 강현식 지사장님. '+caption+v+(interest.value==='event'?' 참가 일정과 신청 방법이 궁금합니다.':interest.value==='golf'?'의 이용 가능 코스와 예약 조건을 알고 싶습니다.':' 관련 상담과 자료를 요청드립니다.');
  $('.copyStatus').textContent='';
}
function loadOptions(index=0){
  const p=items.find(p=>p.id===interest.value);pick.replaceChildren();
  at('pickLabel').hidden=!p;
  if(p){p.options.forEach((opt,i)=>pick.add(new Option(opt[0],i)));pick.selectedIndex=index}
  writeMessage();
}
function inquiry(id,index=0,event=''){
  interest.value=id;eventName=event;loadOptions(index);openBox('inquiry');
}
interest.onchange=()=>{eventName='';loadOptions()};pick.onchange=writeMessage;
msg.oninput=()=>$('.copyStatus').textContent='';
at('copy').onclick=async()=>{
  let ok=false;
  try{await navigator.clipboard.writeText(msg.value);ok=true}catch(e){
    msg.focus();msg.select();try{ok=document.execCommand('copy')}catch(e){}
  }
  $('.copyStatus').textContent=ok?'복사했습니다.':'선택한 문구를 복사해 주세요.';
};
document.addEventListener('click',e=>{
  const b=e.target.closest('button,a');
  $$('details.language[open],details.family[open]').forEach(el=>{if(!el.contains(e.target))el.open=false});
  if(!b)return;
  const d=b.dataset;
  if(b.matches('[data-dismiss]'))b.closest('dialog').close();
  else if(b.closest('#menu')&&b.tagName==='A')at('menu').close();
  else if(d.open)openBox(d.open);
  else if('contact'in d)inquiry(d.contact,0,d.event||'');
  else if(d.column)setCompare(d.column);
  else if(d.detail)detail(d.detail);
  else if(d.filter)chooseGroup(d.filter);
  else if(d.category)visitProducts(d.category);
  else if(d.news){
     selectBtn('[data-news]',b);
     $$('[data-news-list]').forEach(n=>n.hidden=n.dataset.newsList!==d.news);
     queue();
  }
  if(b.closest('.desktop')){
    const group=b.closest('.desktop>div');
    group.classList.add('suppress');b.blur();
  }
});
$$('.desktop>div').forEach(group=>{
  group.addEventListener('pointerleave',()=>group.classList.remove('suppress'));
  group.addEventListener('focusin',()=>group.classList.remove('suppress'));
});
document.addEventListener('keydown',e=>{
 if(e.key!=='Escape')return;
 $$('details.language[open],details.family[open]').forEach(el=>el.open=false);
 if(document.activeElement.closest('.desktop'))document.activeElement.blur();
});
const expand=at('expand');
expand.onclick=()=>{
  const open=expand.getAttribute('aria-expanded')!=='true';
  expand.setAttribute('aria-expanded',String(open));
  $('span',expand).textContent=open?'질문 접기':'질문 더 보기';
  $$('.questions .extra').forEach(d=>{d.hidden=!open;if(!open)d.open=false});
  if(!open)at('faq').scrollIntoView();
};
let reading=null,voice=null;
function stopRead(){
  if(!reading)return;
  $('span',reading).textContent='답변 듣기';reading=null;voice=null;speechSynthesis.cancel();
}
$$('.listen').forEach(button=>{
  if(!('speechSynthesis'in window)){button.hidden=true;return}
  button.onclick=()=>{
    const stop=reading===button;stopRead();if(stop)return;
    reading=button;
    voice=new SpeechSynthesisUtterance(button.previousElementSibling.textContent);
    voice.lang='ko-KR';voice.rate=.97;
    const current=voice;
    voice.onend=()=>{if(voice===current)stopRead()};
    voice.onerror=()=>{if(voice===current){stopRead();$('span',button).textContent='기기 음성 설정 확인'}};
    $('span',button).textContent='듣기 중지';
    speechSynthesis.speak(voice);
  };
  const section=button.closest('details');
  section.ontoggle=()=>{if(!section.open&&reading===button)stopRead()};
});
addEventListener('pagehide',stopRead);
function hashProduct(){
 if(!location.hash.startsWith('#p-'))return;
 const el=at(location.hash.slice(1));if(el)visitProducts('0',el.id.slice(2));
}
hashProduct();addEventListener('hashchange',hashProduct);

// The hero already follows scroll position. Each subsequent element enters only once.
function initSectionMotion(){
  if(reduced.matches || !('IntersectionObserver' in window))return;
  // Keep filter controls stationary for clicks immediately after a section jump.
  const singles=[
    'main .head','#company h3','#filmMedia','#film .splitline','.selectHeadline',
    '.corp-banner','#finder','#featured','.tourlinks','.gallery-head > div:first-child',
    '#membership .actions.center','#golf .actions.center','#travel .actions.center'
  ];
  const groups=[
    '.manager','.years','.brands','.snaps','.benefits','.categories','.productList',
    '.golf','.tiles','.lifefoot','.news','#galleryWall','.questions','#contact .wrap'
  ];
  const candidates=$$(singles.join(',')).map(el=>[el,0]);
  for(const group of $$(groups.join(','))){
    [...group.children].forEach((el,i)=>candidates.push([el,(i%4)*120]));
  }
  // Read positions before changing any styles. Controls revealed by a filter or
  // "more" button should respond immediately, as should all initially visible items.
  const belowFold=el=>el.getClientRects().length && el.getBoundingClientRect().top>=innerHeight;
  const pending=candidates.filter(([el])=>belowFold(el));
  const stats=$$('.stats .stat-value').filter(belowFold);
  function finish(el){
    el.classList.remove('entry-running','entry-pending');
    el.style.removeProperty('--entry-delay');
  }
  const entrances=new IntersectionObserver(entries=>{
    for(const {target,isIntersecting} of entries){
      if(!isIntersecting)continue;
      entrances.unobserve(target);
      if(reduced.matches || target.matches(':focus-within,:target')){
        finish(target);
        continue;
      }
      target.classList.replace('entry-pending','entry-running');
    }
  },{rootMargin:'0px 0px -8% 0px',threshold:.08});
  for(const [el,delay] of pending){
    if(delay)el.style.setProperty('--entry-delay',delay+'ms');
    el.classList.add('entry-pending');
    entrances.observe(el);
  }
  function onEntryEnd(event){
    if(event.animationName==='section-entry')finish(event.target);
  }
  document.addEventListener('animationend',onEntryEnd);
  document.addEventListener('animationcancel',onEntryEnd);

  function countUp(el){
    const text=el.textContent.trim();
    const value=Number(text.replaceAll(',',''));
    const decimals=text.split('.')[1]?.length||0;
    const format=new Intl.NumberFormat('en-US',{minimumFractionDigits:decimals,maximumFractionDigits:decimals});
    const digits=document.createElement('span');
    digits.setAttribute('aria-hidden','true');
    el.append(digits);
    el.classList.add('counting');
    const start=performance.now();
    function step(now){
      const progress=clamp((now-start)/1500);
      if(progress>=1 || reduced.matches){
        digits.remove();
        el.classList.remove('counting');
        return;
      }
      digits.textContent=format.format(value*(1-(1-progress)**3));
      requestAnimationFrame(step);
    }
    step(start);
  }
  const counts=new IntersectionObserver(entries=>{
    for(const {target,intersectionRatio} of entries){
      if(intersectionRatio<.6)continue;
      counts.unobserve(target);
      if(!reduced.matches)countUp(target);
    }
  },{threshold:.6});
  stats.forEach(el=>counts.observe(el));
  reduced.addEventListener('change',()=>{
    entrances.disconnect();
    counts.disconnect();
    pending.forEach(([el])=>finish(el));
  },{once:true});
}
initSectionMotion();
