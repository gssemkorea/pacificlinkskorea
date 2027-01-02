addEventListener('DOMContentLoaded',()=>{
  const url=new URL(location.href);
  function save(values){
    for(const [key,value] of Object.entries(values)){
      if(value)url.searchParams.set(key,value);
      else url.searchParams.delete(key);
    }
    url.hash=location.hash;
    history.replaceState(null,'',url);
  }

  if($('.catalogGrid')){
    const filters=$$('.filters [data-category]');
    function choose(button){
      const category=button.dataset.category;
      selectBtn('.filters [data-category]',button);
      for(const card of $$('.catalogItem'))card.hidden=category!=='0'&&card.dataset.typeId!==category;
      save({category:category==='0'?'':category});
    }
    for(const button of filters)button.onclick=()=>choose(button);
    choose(filters.find(b=>b.dataset.category===url.searchParams.get('category'))||filters[0]);
    for(const b of $$('[data-column]'))b.onclick=()=>setCompare(b.dataset.column);
    for(const b of $$('.otherPlans'))b.onclick=()=>{
      // The shared detail handler opens the card during this click.
      requestAnimationFrame(()=>{
        if(!reader.open||currentId!==b.dataset.detail)return;
        planTrigger.focus({preventScroll:true});
        openPicker(variant,planTrigger);
      });
    };
  }

  if(at('postMeta')){
    const stories=$$('[data-story]');
    const id=stories.length===1?stories[0].dataset.story:(url.searchParams.get('id')||stories[0].dataset.story);
    const story=stories.find(s=>s.dataset.story===id);
    at('missingArticle').hidden=!!story;
    if(story){
      story.hidden=false;
      $('.branchTitle h1').textContent=story.dataset.title;
      document.title=story.dataset.title+' | 퍼시픽링스 수도권지사';
      at('postMeta').textContent=story.dataset.topic+' · 수도권지사';
      for(const link of $$('.siblingNav a')){
        if(link.textContent.trim()===story.dataset.topic)link.setAttribute('aria-current','page');
      }
    }
  }

  refreshPage();
  const form=at('courseFinder');
  if(!form)return;
  const {zones,countries,courses}=JSON.parse(at('courseData').textContent);
  const {area,rate,q}=form.elements;
  const params=url.searchParams;
  let zone=params.get('zone')||'',country=params.get('country')||'';
  if(!Object.hasOwn(zones,zone))zone='';
  if(!courses.some(c=>c.country===country&&(!zone||zone===c.zone)))country='';
  let expanded=false,results=[],shown=0;
  const more=at('countryMore');
  const grid=$('.courseGrid');
  const normalize=text=>text.toLowerCase().replace(/\s+/g,'');
  function chip(label,value,active,fn){
    const button=document.createElement('button');
    button.type='button';
    button.value=value;
    button.textContent=label;
    button.setAttribute('aria-pressed',String(active===value));
    button.onclick=()=>fn(button);
    return button;
  }
  const inZone=c=>!zone||c.zone===zone;
  const inCountry=c=>inZone(c)&&(!country||country===c.country);
  function regions(){
    area.replaceChildren(new Option('전체',''));
    const names=new Set(courses.filter(inCountry).map(c=>c.area).filter(Boolean));
    for(const name of [...names].sort((a,b)=>a.localeCompare(b,'ko')))area.add(new Option(name,name));
  }
  function countryList(){
    const codes=new Set(courses.filter(inZone).map(c=>c.country));
    const buttons=[['','전체'],...Object.entries(countries).filter(([id])=>codes.has(id)).sort(byPopularity(countryTotals))];
    $('.countryGrid').replaceChildren(...buttons.map(([id,name],index)=>{
      const b=chip(name,id,country,button=>{
        country=id;
        selectBtn('.countryGrid button',button);
        regions();
        search();
      });
      b.hidden=!expanded&&index>=12&&id!==country;
      return b;
    }));
    more.hidden=buttons.length<=12;
    more.setAttribute('aria-expanded',String(expanded));
    more.textContent=expanded?'국가 접기':'모든 국가 보기 ('+codes.size+')';
  }
  more.onclick=()=>{expanded=!expanded;countryList()};
  const totals=key=>courses.reduce((map,c)=>map.set(c[key],(map.get(c[key])||0)+1),new Map());
  const zoneTotals=totals('zone'),countryTotals=totals('country');
  const byPopularity=totals=>([a],[b])=>totals.get(b)-totals.get(a);
  for(const [id,label] of [['','전체'],...Object.entries(zones).sort(byPopularity(zoneTotals))]){
    const count=(zoneTotals.get(id)||courses.length).toLocaleString('ko-KR');
    $('.zoneRow').append(chip(label+' '+count,id,zone,button=>{
      zone=id;
      country='';
      expanded=false;
      selectBtn('.zoneRow button',button);
      countryList();
      regions();
      search();
    }));
  }
  function appendResults(){
    const batch=results.slice(shown,shown+12);
    for(const c of batch){
      const card=at('courseTemplate').content.cloneNode(true);
      $('small',card).textContent=c.place;
      $('h3',card).textContent=c.name;
      $('p',card).textContent=c.en;
      $('span',card).textContent=c.rate==='member'?'회원가':'비회원가';
      $('.planTags small',card).textContent=c.limit;
      $('button',card).onclick=()=>{
        inquiry('branch');
        msg.value+='\n희망 골프장 · '+c.name+' ('+c.place+')';
      };
      grid.append(card);
    }
    shown+=batch.length;
    at('courseMore').hidden=shown>=results.length;
  }
  function search(){
    const term=normalize(q.value);
    results=courses.filter(c=>inCountry(c)&&(!area.value||area.value===c.area)&&
      (!rate.value||c.rate===rate.value)&&normalize([c.name,c.en,c.place].join(' ')).includes(term));
    save({zone,country,area:area.value,rate:rate.value,q:q.value.trim()});
    at('courseCount').textContent='총 '+results.length.toLocaleString('ko-KR')+'곳';
    grid.replaceChildren();
    if(!results.length){
      const empty=document.createElement('p');
      empty.textContent='검색 결과가 없습니다. 다른 이름을 입력하거나 조건을 초기화해 주세요.';
      grid.append(empty);
    }
    shown=0;
    appendResults();
  }
  at('courseMore').onclick=()=>{
    const first=shown;
    appendResults();
    grid.children[first].querySelector('button').focus({preventScroll:true});
    grid.children[first].scrollIntoView({block:'start'});
  };
  form.onsubmit=e=>{e.preventDefault();search();at('results').focus({preventScroll:true});at('results').scrollIntoView()};
  area.onchange=rate.onchange=search;
  form.onreset=e=>{
    e.preventDefault();
    q.value=rate.value='';
    $('.zoneRow button').click();
  };
  countryList();
  regions();
  q.value=(params.get('q')||'').slice(0,50);
  for(const field of [area,rate]){
    field.value=params.get(field.name)||'';
    if(field.selectedIndex<0)field.selectedIndex=0;
  }
  search();
});
