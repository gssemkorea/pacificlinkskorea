'use strict';
const $=(q,el=document)=>el.querySelector(q), $$=(q,el=document)=>Array.from(el.querySelectorAll(q));
const items=JSON.parse($('#products-data').textContent);
const storedPlans=new Map();
const icon = name=>'<svg class="ic" aria-hidden="true"><use href="#ic-'+name+'"></use></svg>';
const at = id => document.getElementById(id);
const selectBtn=(query,selected)=> $$(query).forEach(b=>b.setAttribute('aria-pressed',String(b===selected)));
const money=n=>{
  const x=Number(n.replaceAll(',',''));
  return [(x>=10000?Math.floor(x/10000)+'억':''),x%10000?(x%10000).toLocaleString('ko-KR')+'만':''].filter(Boolean).join(' ')+'원';
};
function openBox(key){
  if(key==='menu')for(const group of $$('#menu details'))group.open=false;
  const prev=$('dialog[open]');
  if(prev && !(prev.id==='detail' && at('sheetBody')))prev.close();
  const dlg=at(key);
  if(key==='compare'){
    updateComparison();
    setCompare(innerWidth<925?'5':'all');
  }
  dlg.showModal();dlg.scrollTop=0;
  if(typeof visibility==='function')visibility();
}
for(const dlg of $$('dialog')){
   if(typeof visibility==='function')dlg.addEventListener('close',visibility);
   dlg.addEventListener('click',e=>{if(e.target!==dlg)return;const box=dlg.getBoundingClientRect();if(e.clientX<box.x||e.clientX>box.right||e.clientY<box.y||e.clientY>box.bottom)dlg.close()});
}
const interest=at('interest'),pick=at('pick'),msg=at('message');
let eventName='';
function writeMessage(){
  const name=interest.selectedOptions[0].text;
  const caption=interest.value==='event'&&eventName?eventName:name;
  const v=pick.selectedOptions[0]?' ('+pick.selectedOptions[0].text+')':'';
  msg.value='안녕하세요, 강현식 지사장님. '+caption+v+(interest.value==='event'?' 참가 일정과 신청 방법이 궁금합니다.':interest.value==='golf'?'의 이용 가능 코스와 예약 조건을 알고 싶습니다.':' 관련 상담과 자료를 요청드립니다.');
  if(interest.value==='branch')msg.value=branchMessage();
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
interest.onchange=()=>{eventName='';loadOptions(storedPlans.get(interest.value)??0)};pick.onchange=writeMessage;
msg.oninput=()=>$('.copyStatus').textContent='';
async function copyInquiry(){
  let ok=false;
  try{await navigator.clipboard.writeText(msg.value);ok=true}catch(e){
    msg.focus();msg.select();try{ok=document.execCommand('copy')}catch(e){}
  }
  $('.copyStatus').textContent=ok?'복사했습니다.':'선택한 문구를 복사해 주세요.';
}
at('copy').onclick=copyInquiry;
at('copyChat').onclick=copyInquiry;
document.addEventListener('click',e=>{
  const b=e.target.closest('button,a');
  $$('details.language[open],details.family[open]').forEach(el=>{if(!el.contains(e.target))el.open=false});
  if(!b)return;
  const d=b.dataset;
  if(b.matches('[data-dismiss]'))b.closest('dialog').close();
  else if(d.open){
    if(b.tagName==='A')e.preventDefault();
    openBox(d.open);
  }
  else if(b.closest('#menu')&&b.tagName==='A')at('menu').close();
  else if('contact'in d){
    if(document.body.dataset.entry==='branch'&&!d.contact)branchInquiry();
    else inquiry(d.contact,storedPlans.get(d.contact)??0,d.event||'');
  }
  else if(d.detail){
    if(d.option!==undefined)storedPlans.set(d.detail,Number(d.option));
    detail(d.detail);
  }
  else if(document.body.dataset.entry!=='branch')homeAction(b,d);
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
 for(const group of $$('.desktop>div:is(:focus-within,:hover)'))group.classList.add('suppress');
 if(document.activeElement.closest('.desktop'))document.activeElement.blur();
});

// The static preview also supports opening index.html directly from disk.
if(location.protocol==='file:'){
  for(const a of $$('a[href]')){
    const href=a.getAttribute('href');
    if(href.startsWith('#')||href.includes(':'))continue;
    a.setAttribute('href',href.replace(/\/(?=[?#]|$)/,'/index.html'));
  }
}

if(location.hash==='#install')addEventListener('DOMContentLoaded',()=>openBox('install'),{once:true});

// Collapse the long sitemap on small screens, keeping contacts and policies visible.
const footerMenu=$('footer .siteMap');
if(footerMenu){
  const compactFooter=matchMedia('(max-width:1023px)');
  const sizeFooter=()=>{footerMenu.open=!compactFooter.matches};
  sizeFooter();
  compactFooter.addEventListener('change',sizeFooter);
  const family=$('footer .family');
  family.addEventListener('toggle',()=>{
    if(!family.open)return;
    const box=family.getBoundingClientRect();
    const header=at('header').offsetHeight+($('.branchNav')?.offsetHeight||0);
    const above=box.top-header-12,below=innerHeight-box.bottom-12;
    family.classList.toggle('dropDown',below>above);
    $('div',family).style.maxHeight=Math.max(90,above,below)+'px';
  });
}
