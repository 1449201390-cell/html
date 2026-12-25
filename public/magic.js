// Shared animation for the interactive card and the keepsake film.
const Winter = (() => {
  const {PI,sin,cos,pow,exp}=Math, TAU=PI*2;
  const clamp=x=>x<0?0:x>1?1:x, ease=x=>(x=clamp(x),x*x*(3-2*x));
  let seed=2512;
  const rnd=()=>((seed=(seed*1664525+1013904223)>>>0)/4294967296);
  const flakes=Array.from({length:166},(_,i)=>{let z=pow(rnd(),2);
    return [rnd(),rnd(),(31+z*83)*(rnd()*.4+.85),.65+z*4,19+rnd()*42,rnd()*TAU,.4+1.1*rnd()]});
  const sparks=Array.from({length:98},()=>[rnd()*TAU,rnd(),rnd(),rnd(),rnd()]);
  const stars=[[.076,.108,11],[.846,.059,15],[.918,.285,10],[.23,.295,11],[.772,.31,6],[.118,.358,17],[.335,.044,8],[.89,.341,10],[.571,.322,6]];
  let lamps=[
    [[846,905,104],[749,793,31],[716,830,33],[797,823,24],[623,799,43],[667,868,25],[585,951,28],[431,1070,24]],
    [[21,671,118],[44,765,89],[85,911,90],[97,1054,70],[32,1111,64],[873,721,40],[908,804,28]],
    [[24,886,55],[85,889,43],[50,817,41],[167,860,86],[877,859,54],[920,624,68],[853,714,65],[887,954,56]]
  ];
  function glow(c,x,y,r,alpha,rgb='255,177,58'){
    if(alpha<.001||r<.1)return;
    const g=c.createRadialGradient(x,y,0,x,y,r);
    g.addColorStop(0,'rgba('+rgb+','+alpha+')');
    g.addColorStop(.32,'rgba('+rgb+','+alpha*.54+')');
    g.addColorStop(1,'rgba('+rgb+',0)');
    c.fillStyle=g;c.fillRect(x-r,y-r,r*2,r*2);
  }
  function star(c,x,y,r,col='#ffdd90'){
    c.beginPath();c.moveTo(x,y-r);
    c.quadraticCurveTo(x+r*.08,y-r*.1,x+r*.74,y);
    c.quadraticCurveTo(x+r*.08,y+r*.09,x,y+r);
    c.quadraticCurveTo(x-r*.08,y+r*.09,x-r*.74,y);
    c.quadraticCurveTo(x-r*.08,y-r*.1,x,y-r);
    c.fillStyle=col;c.fill();
  }
  function snow(c,t,w=941,h=1672,indoor=0,amt=1){
    c.save();
    const old=c.globalAlpha,scale=h/1672;
    for(let i=0;i<flakes.length*amt;i++){
      const [ax,ay,v,r,a,p,rate]=flakes[i];
      const px=(ax*941+sin(t*rate+p)*a*.57+t*(5+4*cos(p))+19*sin(.31*t+p*.39)+1180)%1180-88;
      const x=px*w/941,y=((ay*1712+v*t)%1712-20)*scale;
      let al=(.43+.26*sin(t*1.97+p)+r*.048);
      if(y<h*.31 && x>w*.1 && x<w*.9)al*=.46;
      if(indoor)al*=1-indoor*ease((y/h-.39)/.14);
      if(al<=0)continue;
      if(r>4.12){glow(c,x,y,r*scale*3.1,al*.62,'255,247,222');continue;}
      c.globalAlpha=old*al;
      c.fillStyle=i%7===0?'#fff1bc':'#fffcf2';
      c.beginPath();c.ellipse(x,y,r*scale*.85,r*scale,p+t*.54,0,TAU);c.fill();
    }
    c.restore();
  }
  function shimmer(c,t,w=941,h=1672){
    c.save();
    for(let i=0;i<stars.length;i++){
      const [x,y,r]=stars[i],z=.57+.42*sin(t*1.9+i*17);
      glow(c,x*w,y*h,r*2.9,z*.33);star(c,x*w,y*h,r*(.35+z*.85),'rgba(255,221,141,'+(.17+z*.8)+')');
    }
    c.restore();
  }
  function fire(c,t,strength,air){
    if(strength<=.002)return;
    const a=t*1.9;
    c.save();c.translate(472,689);
    const sway=sin(4.4*a)*3.2+sin(7.9*a)*1.8+sin(10.7*a)*1.4;
    c.rotate(.025*sin(8*a)+.07*sin(2.5*a)+air*1.1);
    c.scale(strength*(1-.38*air),strength*(.996+.052*sin(a*3.3)+.035*cos(a*8.75)+air*.21));
    c.globalCompositeOperation='screen';
    glow(c,0,-34,267,.4+sin(a*4)*.04,'255,142,36');
    glow(c,1,-38,127,.62,'255,145,22');
    glow(c,0,-32,69,.83,'255,180,40');
    glow(c,0,41,44,.39,'255,129,36');
    c.globalCompositeOperation='source-over';
    let f=c.createLinearGradient(0,-94,0,8);
    f.addColorStop(0,'#ffb135');f.addColorStop(.36,'#ffe273');f.addColorStop(.69,'#fffcca');f.addColorStop(.97,'#ffba39');f.addColorStop(1,'#f5842c');
    c.fillStyle=f;c.beginPath();c.moveTo(0,4);
    c.bezierCurveTo(-38,1,-18+sway,-48,sway*1.56,-96);
    c.bezierCurveTo(3+sway*1.25,-68,45,-5,0,4);c.fill();
    c.fillStyle='#ffffee';c.beginPath();c.moveTo(-1,0);
    c.bezierCurveTo(-22,-10,0,-43,sway*.68,-64);
    c.bezierCurveTo(9,-42,21,-5,-1,0);c.fill();c.restore();
  }
  function wish(c,u){
    if(u<0||u>4.5)return;
    c.save();
    for(let i=0;i<46;i++){
      const age=u-i*.022;
      if(age<0||age>2.3)continue;
      const x=472+age*48+26*sin(age*4)*age+14*sin(4*u+age*4)*age;
      const y=678-age*145;
      glow(c,x,y,6+age*18,.137*exp(-1.49*age)*(1-ease((u-1)*.8)),'225,239,240');
    }
    c.globalCompositeOperation='screen';
    for(let i=0;i<sparks.length;i++){
      const [a,b,d,e,f]=sparks[i], age=u-d*.41;
      if(age<0)continue;
      const rad=(1-exp(-age*1.35))*(93+510*b);
      const x=472+rad*cos(a)+12*sin(age*4+a)*age;
      const y=676+rad*.75*sin(a)-125*age+age*age*32-110*age*e;
      const alpha=ease(age*8)*(1-ease((age-.28-d*.5)/(1.4+e*1.2)));
      if(alpha<.001)continue;
      c.globalAlpha=alpha*(.74+.26*cos(age*7+f*33));
      const size=2+11*f*f;
      glow(c,x,y,size*2.9,.48);star(c,x,y,size);
    }
    c.restore();
  }
  function scene(c,t,k,off=-1,light=1){
    c.save();c.globalCompositeOperation='screen';
    lamps[k].forEach(([x,y,r],i)=>{let a=.28+.22*sin(2.34*t+2.4*i)+.035*cos(t*5.2);glow(c,x,y,r,a);if(i>0&&a>.21)star(c,x,y,23*(a-.21)*2.5,'#ffeaa3')});
    c.restore();
    if(k===1){fire(c,t,light*(1-ease(off/.25)),ease(off/.23));wish(c,off-.08);}
  }
  return {snow,shimmer,star,glow,scene,ease,clamp};
})();
if(typeof module!=='undefined')module.exports=Winter;

