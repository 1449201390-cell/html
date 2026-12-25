(()=>{
  'use strict';
  const $=id=>document.getElementById(id);
  const pages=['home','cake','hug'], pics=['title','wish','love'],
    titles=['妈妈，生日快乐','妈妈，许个愿吧','妈妈，我爱你'],
    words=['','这一次，先为自己许。','愿你许的愿望，都慢慢实现。'],
    actions=['拆开生日礼物','许好愿了，吹蜡烛','读儿子的信'],
    icons=[$('symbol').getAttribute('d'),'M2 10h13c5 0 5-7 0-7-2 0-3 1-3 3M2 14h20c5 0 5-7 0-7M6 18h11c5 0 5 7 0 7-2 0-3-1-3-3','M3 6h22v16H3z M3 7l11 9L25 7M3 22l8-8m14 8-8-8'];
  const world=$('world'), sky=$('weather'), art=$('light'), light=art.getContext('2d'),weather=sky.getContext('2d'),music=$('melody'),sound=$('music');
  let page=0,muted=false,locked=false,blown=-1,started=-2,last=-1,clock=0,task=0;
  const calm=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const preloads=pics.slice(1).map(name=>{const im=new Image();im.src=name+'.png';return im});
  const resize=()=>{
    let dpr=Math.min(window.devicePixelRatio||1,2);
    let w=sky.clientWidth,h=sky.clientHeight;
    if(w>0&&h>0){sky.width=w*dpr;sky.height=h*dpr}
  };
  window.addEventListener('resize',resize);resize();
  function draw(now){
    requestAnimationFrame(draw);
    if(document.hidden||now-last<(calm?120:30))return;
    clock+=Math.min(.18,Math.max(0,(now-last)*.001));last=now;
    const t=calm?1:clock;
    light.clearRect(0,0,941,1672);
    const age=blown<0?-1:clock-blown;
    Winter.scene(light,t,page,age,Winter.ease((clock-started)/.69));
    let ratio=sky.width/sky.height;
    let width=1672*ratio;
    weather.setTransform(sky.height/1672,0,0,sky.height/1672,0,0);
    weather.clearRect(0,0,width,1672);
    Winter.snow(weather,t,width,1672,page===1?1:0,Math.min(1,.52+ratio*.69));
    Winter.shimmer(weather,t,width,1672);
  }
  requestAnimationFrame(draw);
  function sync(){
    const active=!music.paused;
    sound.setAttribute('aria-pressed',String(active));
    sound.setAttribute('aria-label',active?'暂停音乐':'播放音乐');
  }
  function play(){
    if(muted||!music.paused)return;
    const p=music.play();if(p&&p.catch)p.catch(sync)
  }
  music.addEventListener('playing',sync);music.addEventListener('pause',sync);
  sound.onclick=()=>{muted=!music.paused;if(muted)music.pause();else play();sync()};
  function turn(n,delay=300){
    locked=true;
    world.classList.add('changing');
    clearTimeout(task);
    task=setTimeout(()=>{
      const old=page;
      page=n;blown=-1;started=clock;world.dataset.page=pages[n];
      if(old!==n){
        $(pages[old]).classList.remove('current');$(pages[old]).setAttribute('aria-hidden','true');
        $(pages[n]).classList.add('current');$(pages[n]).removeAttribute('aria-hidden');
      }
      $('date').hidden=n!==0;$('ribbon').hidden=n!==0;
      $('title').src=pics[n]+'.png';$('title').alt=titles[n];
      $('words').textContent=words[n];$('words').hidden=n===0;
      $('symbol').setAttribute('d',icons[n]);$('label').textContent=actions[n];
      $('touch').setAttribute('aria-label',actions[n]);
      $('again').hidden=!n;
      world.classList.remove('changing');
      task=setTimeout(()=>{locked=false},540)
    },calm?Math.min(delay,220):delay);
  }
  function openLetter(){
    $('letter').hidden=false;
    world.setAttribute('inert','');world.setAttribute('aria-hidden','true');
    $('paper').scrollTop=0;$('close').focus()
  }
  function closeLetter(){
    $('letter').hidden=true;world.removeAttribute('inert');world.removeAttribute('aria-hidden');$('next').focus()
  }
  function advance(){
    if(locked)return;
    play();
    if(page===0)turn(1);
    else if(page===1){
      locked=true;blown=clock;
      task=setTimeout(()=>turn(2,360),calm?520:1890)
    }else openLetter()
  }
  function restart(){
    if(!$('letter').hidden)closeLetter();
    try{music.currentTime=0}catch{}
    play();turn(0)
  }
  $('next').onclick=advance;$('touch').onclick=advance;
  $('again').onclick=restart;$('replay').onclick=restart;$('close').onclick=closeLetter;
  $('letter').onclick=e=>{if(e.target===$('letter'))closeLetter()};
  document.addEventListener('keydown',e=>{
    if($('letter').hidden)return;
    if(e.key==='Escape')closeLetter();
    if(e.key==='Tab'){
      if(e.shiftKey&&document.activeElement===$('close')){e.preventDefault();$('replay').focus()}
      else if(!e.shiftKey&&document.activeElement===$('replay')){e.preventDefault();$('close').focus()}
    }
  });
  let resume=false;
  document.addEventListener('visibilitychange',()=>{
    if(document.hidden){resume=!music.paused;music.pause()}else if(resume)play()
  });
})();

