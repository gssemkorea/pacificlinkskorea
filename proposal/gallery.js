(() => {
  const gallery=at('gallery'), wall=at('galleryWall'), more=at('galleryMore');
  const cards=$$('.album',wall), filters=$$('[data-gallery-filter]',gallery);
  const viewer=at('galleryViewer'), photo=at('galleryPhoto'), pager=$('.gallery-pager',viewer);
  const [prev,next]=$$('button',pager);
  let photos=[], index=0;

  function layout(expanded) {
    const category=filters.find(b=>b.getAttribute('aria-pressed')==='true').dataset.galleryFilter;
    const matches=cards.filter(b=>category==='전체'||b.dataset.album===category);
    const visible=expanded?matches:matches.slice(0,5);
    for(const card of cards) {
      card.hidden=!visible.includes(card);
      card.classList.toggle('lead-album',card===visible[0]);
    }
    wall.dataset.count=visible.length;
    wall.classList.toggle('all-albums',expanded);
    at('galleryActions').hidden=matches.length<=5;
    more.setAttribute('aria-expanded',String(expanded));
    $('span',more).textContent=expanded?'대표 사진으로 돌아가기':'앨범 '+matches.length+'개 모두 보기';
    queue();
  }
  filters.forEach(btn=>btn.onclick=()=>{
    selectBtn('[data-gallery-filter]',btn);
    layout(false);
  });
  more.onclick=()=>{
    layout(more.getAttribute('aria-expanded')!=='true');
    gallery.scrollIntoView({block:'start'});
    $('.album:not([hidden])',wall).focus({preventScroll:true});
  };

  function display(i) {
    index=(i+photos.length)%photos.length;
    const image=photos[index];
    photo.alt=image.alt;
    photo.src=image.src;
    $('span',pager).textContent=(index+1)+' / '+photos.length;
  }
  for(const card of cards) card.onclick=()=>{
    photos=[$('.album-cover img',card),...$$('img',$('template',card).content)];
    at('galleryAlbum').textContent=$('strong',card).textContent;
    at('galleryInfo').textContent=[card.dataset.album,$('.album-meta',card)?.textContent].filter(Boolean).join(' · ');
    prev.hidden=next.hidden=photos.length===1;
    display(0);
    openBox('galleryViewer');
  };
  prev.onclick=()=>display(index-1);
  next.onclick=()=>display(index+1);
  viewer.addEventListener('keydown',e=>{
    if(e.key==='ArrowRight')display(index+1);
    if(e.key==='ArrowLeft')display(index-1);
  });
  let start;
  photo.addEventListener('touchstart',e=>{start=e.touches.length===1?e.touches[0]:null},{passive:true});
  photo.addEventListener('touchend',e=>{
    if(!start||e.touches.length)return;
    const end=e.changedTouches[0],dx=end.clientX-start.clientX;
    if(Math.abs(dx)>55&&Math.abs(dx)>1.5*Math.abs(end.clientY-start.clientY))
      display(index+(dx<0?1:-1));
    start=null;
  });
  new IntersectionObserver(([entry])=>{
    document.body.classList.toggle('readingGallery',entry.isIntersecting);
  }).observe(gallery);
})();
