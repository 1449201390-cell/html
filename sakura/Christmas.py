#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""樱花粉粒子圣诞树 · 只需 Python 3.8+，无需安装其他包。
直接运行即可生成 public/index.html。也可以指定收件人和署名
    python Christmas.py --to "小雪" --sender "阿星" -o "Gift.html"
浏览器负责实时显示与交互。所有坐标、字体和渲染代码都包含在生成的文件中。
"""
import argparse
import os
import base64
import html
import math
from pathlib import Path
import random
import struct

RECIPIENT = os.environ.get("CARD_TO", "xxx")
SENDER = os.environ.get("CARD_FROM", "xxx")
SEED = 1225
MUSIC = "chimes.mp3"


def make_fir(seed):
    """生成三维树枝、侧枝、松针和装饰灯。以树高为 1，向下为正 y。"""
    rng = random.Random(seed)
    u, gauss, chance = rng.uniform, rng.gauss, rng.random
    sin, cos = math.sin, math.cos
    data = bytearray()
    # 坐标保留至 1/28000 树高。粒径为 0.10–0.50，另存色号和亮度。
    vertex = struct.Struct('<hhhBBB')

    def emit(x, y, z, size, tint, brightness):
        data.extend(vertex.pack(round(28000*x), round(28000*y), round(28000*z),
                                round(100*max(.10, min(.50, size))), tint,
                                round(max(1, min(255, brightness * 185)))))

    def dust(x, y, z, light, tip=0):
        tone = chance()
        tint = (0 if tone < .19 else 1 if tone < .51 else 2 if tone < .80
                else 3 if tone < .94 else 4)
        size = .10 + .24 * chance()**2.4
        if chance() < .03:
            tint, size = 5, u(.21, .42)
        if tip and chance() < .24:
            tint = 3
        emit(x, y, z, size, tint, light * u(.42, 1.24))

    for i in range(11):
        h = .076 + .917 * (i/10)**1.14
        spread = .395 * h**.97 + .007
        count = 7 + int(14*h**.74)
        offset = u(0, math.tau)
        for j in range(count):
            az = offset + math.tau * (j+u(-.23, .23))/count
            radius = spread * u(.85, 1.08)
            xdir, zdir = sin(az), cos(az)
            end = h + u(-.021, .021) * (.4+h)
            drop = min(end * .91, (.076 + .169*h) * u(.80, 1.15))
            hook = u(.028, .095) * (.35 + .74*h)
            curve = u(-.19, .19)
            brightness = u(.74, 1.15)

            def limb(t):
                a = az + curve*(1-t)
                r = radius*t
                y = end - drop*(1-t)**1.27 + hook*t**3*(1-t)*5.6
                return r*sin(a), y, r*cos(a)

            # 每根主枝均带有弯曲的侧梢，各个方向上都能看到树冠的分层。
            for k in range(int(10+37*h)):
                t = u(.15, 1)
                x, y, z = limb(t)
                s = .002 + .006*h*(1-t)
                dust(x+gauss(0,s), y+gauss(0,s), z+gauss(0,s),
                     brightness*(.28+.68*t), t>.85)
            side_count = int(7+10*h**.7)
            for k in range(side_count):
                t = .16+.8*(k+chance())/side_count
                x, y, z = limb(t)
                reach = (.026+.077*h) * (.28 + 1-t) * u(.66,1.24)
                direction = az + (-1 if k%2 else 1)*u(.46, 1.34)
                dx, dz = sin(direction)*reach, cos(direction)*reach
                dy = reach*u(-.64, .52)
                bow = u(.14, .44)*reach
                for n in range(int(6+6*h)):
                    f = chance()
                    w = (.0022+.008*h)*(1.12-f*.62)
                    X, Y, Z = x+dx*f, y+dy*f+bow*f*(1-f)*4, z+dz*f
                    dust(X+gauss(0,w), Y+gauss(0,w), Z+gauss(0,w),
                         brightness*(.27+.68*t+.30*f), f>.76)
            # 明亮的淡金色饰灯和白粉色星芒。
            for _ in range(rng.randint(1, 3)):
                t = u(.63,1.0)
                x, y, z = limb(t)
                color = rng.choice([5,5,6,6,7,8])
                emit(x+gauss(0,.012), y+u(-.021,.018), z+gauss(0,.012),
                     u(.29,.50), color, u(.86,1.34))

    # 轮廓上的浮动微光和树芯的暗部，避免出现完美的实心圆锥。
    for _ in range(3900):
        y = chance()**.70
        a = u(0, math.tau)
        r = (.009+.408*y**.95)*(u(.1,.84) if chance()<.48 else u(.82,1.16))
        dust(r*sin(a), y+gauss(0,.008), r*cos(a), u(.28,.83))

    return base64.b64encode(data).decode('ascii')


def css_tree(raw,seed):
    """将同一组空间粒子分布到交叉的竖直平面上，预览器只需 HTML 和 CSS。"""
    rng = random.Random(791 + seed)
    rnd = rng.random
    layers = {}
    def length(n):
        v = ('%.4f'%n).rstrip('0').rstrip('.')
        if v in ('-0','0'):return '0'
        return v.replace('0.', '.',1)+'em' if v.startswith(('0.','-0.')) else v+'em'

    def stamp(dest, x, y, d, color, light=0):
        pos = length(x)+' '+length(y)
        spread = length(.5*(d-.004))
        dest.append(pos+' 0 '+spread+' #'+color)
        if light:
            dest.append(pos+' '+length(.010*light)+' '+length(d*.30)+' #'+color[:3]+'a')
    def dot(x,y,z,d,color,light=0):
        swap = abs(x)>abs(z)
        if rnd()<.17:swap = not swap
        flat,depth = (-z,x) if swap else (x,z)
        depth = round(depth/.036)
        dest=layers.setdefault((swap,depth),[])
        stamp(dest,flat,y-.5,d,color,light)
    palette=['c255','f488','f798','fbca','fedb','fdaa','feac','ffed','f9ce']
    for x,y,z,size,tint,bright in struct.iter_unpack('<hhhBBB',base64.b64decode(raw)):
        if tint<5 and rnd()>.34: continue
        x,y,z=x/28000,y/28000,z/28000
        d=.002+size/9500
        col=palette[tint][:3]+format(max(3,min(15,round(.086*bright))),'x')
        if tint>=5:
            col=palette[tint];d*=1.18
        dot(x,y,z,d,col,1 if tint>=5 and size>30 else .8 if rnd()<.023 else 0)
    # 分层粒子群从四周飞入。每层有独立的初始位置、方向和抵达时间。
    planes=[]
    for j,((swap,depth),points) in enumerate(sorted(layers.items())):
        theta=j*2.39996323
        dist=.62+.94*rnd()
        x=math.cos(theta)*dist
        z=math.sin(theta)*dist
        y=(rnd()-.5)*1.8
        tilts=(rnd()-.5)*202
        finish=2.65+2.45*rnd()
        rot='rotateY(90deg) ' if swap else ''
        params='--dx:%s;--dy:%s;--dz:%s;--tilt:%.1fdeg;--time:%.2fs;--dest:%stranslateZ(%s)' % (
            length(x),length(y),length(z),tilts,finish,rot,length(depth*.036))
        planes.append('<i class="needles" style="%s;box-shadow:%s"></i>'%(params,','.join(points)))
    # 光带按自下而上的顺序逐段点亮，每一段均保留绕树轴的空间位置。
    for j in range(96):
        u=1-(j+.5)/96
        a=u*4.10*math.tau-1.6
        radius=.014+.432*u
        zz=radius*math.cos(a)
        xx=radius*math.sin(a)
        piece=[]
        for k in range(28):
            v=1-(j+(k+rnd())/28)/96
            ang=v*4.10*math.tau-1.6
            sigma=.0025 if k%3 else .010
            r=.014+.432*v+rng.gauss(0,sigma*.42)
            x=r*math.sin(ang)-xx
            z=r*math.cos(ang)-zz
            y=.016+.974*v+.011*math.sin(ang*2)+rng.gauss(0,sigma)-.50
            stamp(piece, x*math.cos(a)-z*math.sin(a), y,
                  .002+rnd()*.0045,rng.choice(['ffec','fdac','feac','fc99']),1.05 if k%10==0 else 0)
        planes.append('<i class="ribbon" style="--when:%.3fs;transform:translate3d(%s,0,%s) rotateY(%.4frad);box-shadow:%s"></i>'%(
          4.82+2.85*j/96,length(xx),length(zz),a,','.join(piece)))
    base=[]
    for i in range(2900):
        a=rnd()*math.tau
        r=.51+.025*math.cos(2*a)+rng.gauss(0,.009 if i%2 else .054)
        stamp(base,r*math.sin(a),r*math.cos(a),.003+rnd()*.005,
              rng.choice(['f6aa','f69c','fdbd','f389','fccd']),1.8 if i%14==1 else 0)
    stardust=[]
    for band in range(9):
        stars=[]
        for j in range(158):
            x,y=(rnd()-.5)*2.6,(rnd()-.5)*1.65
            shade=rng.choice(['fbcf','f9be','ffde','bddf','fcbc','fffd'])
            stamp(stars,x,y,.0019+.004*rnd()**2,shade,.78 if j%9==0 else 0)
        stardust.append('<i class="stardust" style="--flight:%.3fs;--arc:%.1fdeg;box-shadow:%s"></i>'%(
            3.2+band*.22,(-1 if band%3==1 else 1)*(20+rnd()*48),','.join(stars)))
    return ''.join(stardust)+'<div class="incline"><div class="turn"><div class="swipe-angle"><div class="spin"><div class="arrival">' + ''.join(planes) + '</div></div></div></div></div><div class="floor"><div class="orbit"><i style="box-shadow:'+','.join(base)+'"></i></div></div>'


def turns():
    inputs,labels,styles=[],[],[]
    icon='<svg viewBox="0 0 30 16" aria-hidden="true"><path d="M27 8H3m7-6L3 8l7 6"/></svg>'
    for i in range(8):
        inputs.append('<input class="rot" type="radio" id="r%d" name="turn" aria-label="角度 %d°"%s>'%(i,45*i,' checked' if i==0 else ''))
        labels.append('<span class="directions p%d"><label class="dir left" for="r%d" aria-label="向左转">%s</label><label class="dir right" for="r%d" aria-label="向右转">%s</label></span>'%(i,(i+7)%8,icon,(i+1)%8,icon))
        mat='translateZ(0)' if i==0 else 'rotateY(%ddeg)'%(i*45)
        styles.append('#r%d:checked~#backup .turn{transform:%s}#r%d:checked~footer .p%d{display:flex}'%(i,mat,i,i))
    return ''.join(inputs),''.join(labels),'\n'.join(styles)



def build(to=RECIPIENT, sender=SENDER, seed=SEED):
    geo = make_fir(seed)
    inputs, pairs, states=turns()
    angles = ''.join('#r%d:checked~#backup .s%d{display:flex}'%(i,i) for i in range(8))
    taps = ''.join('<div class="taps s%d"><label for="r%d"></label><label for="r%d"></label></div>'%(i,(i+7)%8,(i+1)%8) for i in range(8))
    page = (TEMPLATE.replace('@@TREE@@', geo)
            .replace('@@LAYERS@@', css_tree(geo,seed))
            .replace('@@RADIOS@@', inputs).replace('@@ARROWS@@', pairs)
            .replace('@@TURNSTYLES@@',states+angles).replace('@@TAPS@@',taps)
            .replace('@@REGULAR@@', REGULAR).replace('@@ITALIC@@', ITALIC)
            .replace('@@OFL@@', LICENSE)
            .replace('@@MUSIC@@', MUSIC))
    return (page.replace('@@TO@@', html.escape(to).replace('@', '&#64;'))
            .replace('@@FROM@@', html.escape(sender)))


def main():
    parser = argparse.ArgumentParser(description='生成可以离线打开的粒子圣诞贺卡')
    parser.add_argument('--to', default=RECIPIENT, help='收件人')
    parser.add_argument('--sender', default=SENDER, help='署名')
    parser.add_argument('--seed', type=int, default=SEED, help='改变树枝的分布')
    parser.add_argument('-o', '--output', type=Path,
                        default=Path(__file__).resolve().parent / 'public' / 'index.html')
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(build(args.to, args.sender, args.seed), encoding='utf-8')
    print(args.output.resolve())


TEMPLATE = r'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#000000">
<title>Merry Christmas 🎄</title>
<meta name="robots" content="noindex,nofollow,noarchive">
<meta name="referrer" content="no-referrer">
<meta name="description" content="一棵送给你的圣诞树。左右滑动旋转，轻触夜空放烟花。">
<meta property="og:title" content="Merry Christmas 🎄">
<meta property="og:description" content="一棵送给你的圣诞树。左右滑动旋转，轻触夜空放烟花。">
<meta property="og:image" content="/star.jpg">
<meta property="og:type" content="website">
<meta name="format-detection" content="telephone=no">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Cpath d='M16 0L20 11L32 12L22 20L26 32L16 25L6 32L10 20L0 12L12 11Z' fill='%23ffdfab'/%3E%3C/svg%3E">
<style>
*{box-sizing:border-box}
html,body{margin:0;background:#000;color:#f7f6fa;overflow:hidden;width:100%;height:100%}
body{font:400 18px/1 "Cormorant Garamond","Songti SC",SimSun,serif;-webkit-tap-highlight-color:transparent;user-select:none}
main{position:relative;width:100%;height:100%;height:100dvh;isolation:isolate;overflow:hidden}
/* 预览器可能只解析 HTML 和 CSS。第一帧绘制完成前，使用无需运行脚本的三维粒子树。 */
#backup{position:absolute;inset:0;pointer-events:none;background:#000;overflow:hidden}
#backup::before,#backup::after{content:"";position:absolute;inset:0;opacity:.65;pointer-events:none;
  background:
  radial-gradient(circle at 14px 44px,#fbe2ef 0,transparent 1.6px),
  radial-gradient(circle at 93px 153px,#d5ddff 0,transparent 1.9px),
  radial-gradient(circle at 180px 120px,#fff 0,transparent 1.3px),
  radial-gradient(circle at 48px 225px,#ffc776 0,transparent 1.2px),
  radial-gradient(circle at 244px 64px,#f5faff 0,transparent 2.2px),
  radial-gradient(circle at 204px 200px,#fff 0,transparent 1.1px),
  radial-gradient(circle at 103px 260px,#ffc6eb 0,transparent 1.3px);
  background-size:279px 281px;animation:flake 19s linear infinite}
#backup::after{opacity:.32;transform:scale(1.31) scaleX(-1);animation-duration:13s;animation-delay: -9s}
@keyframes flake{to{background-position:0 281px}}

@media(prefers-reduced-motion:reduce){#backup::before,#backup::after{animation:none}}
main.live #backup{display:none}
main:not(.live) #night,main:not(.live) #star{visibility:hidden}



#night{position:absolute;inset:0;width:100%;height:100%;touch-action:none;display:block;cursor:grab}
#night:active{cursor:grabbing}
#star{position:absolute;pointer-events:none;opacity:0;left:50%;transform:translate(-50%,-50%);overflow:visible}
header,footer{position:absolute;left:0;width:100%;text-align:center;pointer-events:none;white-space:nowrap}
header{top:max(6.8vh,env(safe-area-inset-top));top:max(6.8dvh,env(safe-area-inset-top))}
h1{margin:0;font:470 min(7.8vh,11.7vw)/.99 "Cormorant Garamond",serif;letter-spacing:.005em;color:#f6dda6;text-shadow:0 0 18px #ffb86429,0 0 46px #f89e6524}
h1 span{background:linear-gradient(170deg,#fff1cd 10%,#f2d395 43%,#fff1d1 65%,#ebc480 92%);background-clip:text;-webkit-background-clip:text;color:transparent}
#to,#signed{display:inline-block;max-width:68vw;text-overflow:ellipsis;overflow:hidden;white-space:nowrap;line-height:1.25;color:#f0eef2;letter-spacing:.042em;transition:color .22s;text-shadow:0 0 12px #ffd7f347}
.address{display:flex;justify-content:center;align-items:center;gap:.65em;margin-top:1.1vh;font-style:italic;font-size:min(3.15vh,5.8vw);font-weight:500}
.rule{display:inline-block;width:min(13vw,7.2vh);height:1px;background:linear-gradient(90deg,transparent,#dfbd8399);position:relative}
.rule::after{content:"";position:absolute;right:0;top:50%;width:.32em;height:.32em;transform:translate(50%,-50%);background:#ffe2ac;clip-path:polygon(50% 0,61% 38%,100% 50%,61% 62%,50% 100%,39% 62%,0 50%,39% 38%)}
.rule:last-child{transform:rotate(180deg)}
footer{bottom:max(6.9vh,env(safe-area-inset-bottom));bottom:max(6.9dvh,env(safe-area-inset-bottom));display:flex;align-items:center;justify-content:center}
.hint{font-size:clamp(9px,min(1.63vh,2.8vw),20px);line-height:1.4;font-weight:500;letter-spacing:.35em;color:#d9d8e2;display:flex;align-items:center;gap:1.3em}
.hint svg{width:2.6em;height:.79em;stroke:#ccc5cd;stroke-width:1;fill:none;opacity:.78}
.hint svg:last-child{transform:scaleX(-1)}
#signed{position:absolute;right:max(5.3vw,env(safe-area-inset-right));font-size:min(2.95vh,5.4vw);max-width:24vw;font-style:italic;font-weight:500}
@media(max-aspect-ratio: 9/10),(max-width:560px){
  footer{bottom:max(6.9dvh,calc(env(safe-area-inset-bottom) + 4.2dvh))}
  #signed{bottom:-4.35dvh;right:6vw;max-width:72vw}
  .hint{font-size:min(2.85vw,1.62vh)}
  .hint svg{width:2.1em}
}
/* 兼容模式下的立体树：按相同的模型坐标在空间中排布粒子，自动旋转和手动转向互相独立。 */
#backup {--height:53vh;--height:53dvh;--stretch:1;pointer-events:auto;timeline-scope:--swipe}
.rot{position:absolute;width:1px;height:1px;opacity:0;pointer-events:none;padding:0;border:none}
#backup .space{position:absolute;top:54%;left:50%;font-size:var(--height);width:0;height:0;transform:scaleX(var(--stretch));pointer-events:none}
#backup .space div{position:absolute;top:0;left:0;transform-style:preserve-3d;width:0;height:0}
#backup i{position:absolute;width:.004em;height:.004em;border-radius:50%;top:-.002em;left:-.002em}
#backup .incline{transform:rotateX(-8deg)}
#backup .turn{transition:transform .6s ease-in-out}
#backup .spin{animation:revolve 13s linear infinite}
@keyframes revolve{from{transform:rotateY(0deg)}to{transform:rotateY(360deg)}}
#backup .floor{transform:translateY(.533em) rotateX(79deg)}
#backup .orbit{animation:spindust 10s linear infinite}
@keyframes spindust{to{transform:rotate(360deg)}}
#backup .space::before{content:'';position:absolute;width:.76em;height:1.02em;left:-.38em;top:-.50em;background:radial-gradient(ellipse at 50% 72%,#6d0b32aa,transparent 68%),radial-gradient(ellipse 27% 56% at 50% 40%,#fa508826,transparent 100%);clip-path:polygon(50% 0%,100% 100%,0% 100%);animation:breathe 2.7s ease-in-out infinite alternate}
@keyframes breathe{to{opacity:.55}}
#backup .crown{position:absolute;top:-.536em;left:0;transform:translate(-50%,-50%);width:.073em;height:.073em;background:linear-gradient(45deg,#ffd481,#fffedf,#ffdf91);clip-path:polygon(50% 0,62% 36%,100% 37%,70% 59%,81% 96%,50% 74%,19% 96%,30% 59%,0 37%,38% 36%)}
#backup .space::after{content:"";position:absolute;width:.18em;height:.18em;top:-.626em;left:-.09em;background:radial-gradient(circle,#fffcdaaa,#ffd97645 24%,transparent 66%);animation:breathe 1.5s alternate infinite}
#backup .floor:after{content:'';position:absolute;top:-.515em;left:-.515em;width:1.03em;height:1.03em;box-shadow:0 0 .04em .007em #ff54959c,inset 0 0 .07em .018em #ff459a80;border:.004em solid #ff90baaf;border-radius:50%}
#backup .spark{position:absolute;width:.038em;height:.038em;transform:translate(-50%,-50%);background:#fffad6;clip-path:polygon(0 50%,43% 44%,50% 0,57% 44%,100% 50%,57% 56%,50% 100%,43% 56%);animation:glint 2.4s infinite alternate}
@keyframes glint{0%,45%{opacity:.1}85%{opacity:1}100%{opacity:.41}}
#backup .slide{display:none}
#backup .hit{position:absolute;left:0;width:100%;height:66%;top:21%;pointer-events:none}
.directions{display:none;position:absolute;inset:0;align-items:center;justify-content:space-between;pointer-events:none}
.hint{position:relative;justify-content:center;min-width:234px;padding:0 54px;font-weight:500;line-height:1.35}
.hint .dir{width:44px;height:44px;display:grid;place-items:center;cursor:pointer;pointer-events:auto;touch-action:manipulation}
.hint .dir:before{content:"";position:absolute;width:34px;height:34px;border:1px solid #d9b88882;border-radius:50%;transition:background .18s}
.hint .dir:hover:before,.hint .dir:active:before{background:#ffcf8640;border-color:#f4d4a0}
.hint .dir svg{height:14px;width:23px;stroke:#f5d7a4;stroke-width:1.5;opacity:1}
.hint .left svg:last-child{transform:none}
.hint .right svg{transform:scaleX(-1)}
.hint .words{font-size:clamp(11px,1.6vh,18px);letter-spacing:.28em;padding-left:.28em}
.rot:focus-visible~footer .hint{outline:1px solid #dfbe8a;outline-offset:10px}
main:not(.live) .words{font-size:0}
main:not(.live) .words:before{content:"点击箭头旋转";font:400 clamp(12px,1.6vh,17px) "Songti SC",SimSun,serif;letter-spacing:.19em}
@media (max-aspect-ratio:3/5){#backup{--stretch:.76}}
@media (max-aspect-ratio:1/2){#backup{--stretch:.67}}
@media (max-aspect-ratio:2/5){#backup{--stretch:.56}}
@media (max-height:490px){.hint .dir:before{width:27px;height:27px}.hint .dir svg{width:18px}#backup{--height:50vh}}
@supports (animation-timeline:scroll(x)) {
  #backup .slide{display:block;position:absolute;inset:0;overflow-x:scroll;overflow-y:hidden;scrollbar-width:none;touch-action:pan-x;scroll-timeline:--swipe x;overscroll-behavior-x:contain}
  #backup .slide::-webkit-scrollbar{display:none}
  #backup .slide:before{content:"";display:block;width:360%;height:100%}
  #backup .swipe-angle{animation:hand 1s linear both;animation-timeline:--swipe}
  @keyframes hand{0%{transform:rotateY(0deg)}100%{transform:rotateY(-860deg)}}
}
@media(prefers-reduced-motion:reduce){
 #backup .spin,#backup .orbit,#backup .spark,#backup .space::before,#backup .space::after{animation:none}
 #backup .turn{transition-duration:.24s}
}
@@TURNSTYLES@@
#backup .slide{display:block;position:absolute;top:20%;left:0;width:100%;height:67%}
#backup .slide:before{position:absolute;top:0;left:0;pointer-events:none}
#backup .taps{position:sticky;top:0;left:0;width:100%;height:100%;display:none}
#backup .taps label{cursor:pointer;display:block;flex:1;touch-action:pan-x}
#motion,.hint .toggle{display:none}
@media(prefers-reduced-motion:reduce){
 #motion{display:block;position:absolute;top:50%;left:50%;pointer-events:none;opacity:0;width:1px;height:1px;padding:0}
 .hint .words{display:none}
 .hint .toggle{display:block;position:relative;cursor:pointer;pointer-events:auto;font:400 clamp(13px,1.6vh,17px) "Songti SC",SimSun,serif;letter-spacing:.19em;padding:10px 0;margin:-10px 0;touch-action:manipulation}
 .toggle span:last-child,#motion:checked~footer .toggle span:first-child{display:none}
 #motion:checked~footer .toggle span:last-child{display:block}
 #motion:focus-visible~footer .toggle{outline:1px solid #edc989;outline-offset:3px}
 #backup .spin{animation:revolve 13s linear infinite paused}
 #backup .orbit{animation:spindust 10s linear infinite paused}
 #motion:checked~#backup .spin,#motion:checked~#backup .orbit{animation-play-state:running}
}
@media(hover:hover) and (prefers-reduced-motion:no-preference){
 #backup .incline{transition:transform .8s ease}
 #backup:has(.taps label:first-child:hover) .incline{transform:rotateX(-8deg) rotateY(-27deg)}
 #backup:has(.taps label:last-child:hover) .incline{transform:rotateX(-8deg) rotateY(27deg)}
}
#backup .space::before{background:radial-gradient(ellipse 48% 38% at 50% 71%,#c914537a,transparent 100%),radial-gradient(ellipse 26% 56% at 50% 43%,#fa50884b,transparent 100%);clip-path:none}


/* 在不允许脚本的预览器里，也可以通过原生控件重播整个入场过程。 */
#again{position:absolute;width:1px;height:1px;opacity:0;pointer-events:none;border:none;padding:0}
.replay{position:absolute;left:calc(max(5.3vw,env(safe-area-inset-left)) - 9px);padding:0 9px;height:42px;display:flex;align-items:center;gap:7px;pointer-events:auto;cursor:pointer;color:#e4d4b9;font:400 clamp(12px,1.55vh,18px)/1 "Songti SC",SimSun,serif;letter-spacing:.08em;touch-action:manipulation}
.replay svg{height:1.32em;width:1.32em;transition:transform .55s}
.replay:hover{color:#fff4db}
.replay:active svg{transform:rotate(-160deg)}
#again:focus-visible~footer .replay{outline:1px solid #ddc591;outline-offset:1px}
@media(max-aspect-ratio:9/10),(max-width:560px){
 .replay{bottom:calc(-4.35vh - 10px);bottom:calc(-4.35dvh - 10px);height:40px;left:calc(6vw - 9px);font-size:clamp(12px,3.3vw,15px)}
 #signed{max-width:55vw}
}
@media(max-height:480px) and (max-width:560px){.replay{bottom:-11px;left:1vw}.replay span{display:none}}
#backup .safe-sky{position:absolute;inset:0;pointer-events:none;-webkit-mask-image:linear-gradient(transparent 17%,black 22%,black 88%,transparent 91%);mask-image:linear-gradient(transparent 17%,black 22%,black 88%,transparent 91%)}
#backup .arrival{animation:var(--unfurl) 5.1s cubic-bezier(.30,.12,.56,1) both}
@keyframes unfurl{0%{transform:rotateY(-219deg)}100%{transform:rotateY(0deg)}}
#backup .needles{transform:var(--dest);animation:var(--gather) var(--time) cubic-bezier(.29,.06,.39,1) both}
@keyframes gather{0%{transform:translate3d(var(--dx),var(--dy),var(--dz)) rotateZ(var(--tilt)) scale(1.48) var(--dest);opacity:.35}40%{opacity:.63}100%{transform:translate3d(0,0,0) rotateZ(0deg) scale(1) var(--dest);opacity:1}}
#backup .floor{animation:var(--ground) 2.25s 2.65s ease-out both}
@keyframes ground{0%{transform:translateY(.533em) rotateX(79deg) scale(.46);opacity:0}75%{opacity:.85}100%{transform:translateY(.533em) rotateX(79deg) scale(1);opacity:1}}
#backup .ribbon{animation:var(--threadLight) .46s var(--when) both ease-out,var(--shimmer) 2.7s calc(var(--when) + .46s) infinite alternate ease-in-out}
@keyframes threadLight{0%{opacity:0}60%{opacity:1}100%{opacity:.95}}
@keyframes shimmer{from{opacity:.95}to{opacity:.61}}
#backup .space::before{animation:var(--blush) 2.8s 1.8s both,var(--flicker) 2.7s 4.6s ease-in-out infinite alternate}
@keyframes blush{0%{opacity:0}100%{opacity:1}}
#backup .crown{animation:var(--starRise) 1.28s 3.57s ease-out both}
@keyframes starRise{0%{opacity:0;transform:translate(-50%,-50%) rotate(-48deg) scale(.14)}72%{opacity:1;transform:translate(-50%,-50%) rotate(4deg) scale(1.18)}100%{opacity:1;transform:translate(-50%,-50%) rotate(0deg) scale(1)}}
#backup .space::after{animation:var(--haloRise) 1.2s 3.72s both,var(--flicker) 1.5s 4.92s alternate infinite}
@keyframes haloRise{0%{opacity:0;transform:scale(.25)}70%{opacity:1;transform:scale(1.5)}100%{transform:scale(1);opacity:.9}}
#backup .spark{animation:var(--blinkIn) 1.5s 3.1s both,var(--sparkGlow) 2.4s calc(4.6s - var(--offset)) infinite alternate}
@keyframes blinkIn{0%{opacity:0}100%{opacity:.18}}
@media(prefers-reduced-motion:reduce){
 #backup .arrival{animation-duration:5s}
 #backup .ribbon{animation:var(--threadLight) .46s var(--when) both}
 #backup .spark{animation:var(--blinkIn) 1.5s 3.1s both}
 #backup .space::before{animation:var(--blush) 2.8s 1.8s both}
 #backup .space::after{animation:var(--haloRise) 1.2s 3.72s both}
}

@keyframes flicker{0%{opacity:1}100%{opacity:.55}}
@keyframes sparkGlow{0%,45%{opacity:.1}85%{opacity:1}100%{opacity:.41}}
#backup .stardust{animation:var(--infall) var(--flight) cubic-bezier(.35,.08,.54,.96) both;opacity:0}
@keyframes infall{0%{opacity:.78;transform:rotate(var(--arc)) scale(1.15)}60%{opacity:.95}100%{opacity:0;transform:rotate(0deg) scale(.29)}}
@media(max-height:640px) and (max-aspect-ratio:9/10){
 footer{bottom:max(8.9dvh,calc(env(safe-area-inset-bottom) + 6dvh))}
 #signed{bottom:-6.5dvh}
 .replay{bottom:calc(-6.5dvh - 10px)}
}
@media (max-width: 340px){.hint{min-width:212px;padding:0 44px}.hint .words{letter-spacing:.18em}}
@media(max-height:640px) and (max-aspect-ratio:9/10){#backup{--height:51dvh}#backup .space{top:52%}}

#backup{--unfurl:unfurl;--gather:gather;--ground:ground;--threadLight:threadLight;--shimmer:shimmer;--blush:blush;--starRise:starRise;--haloRise:haloRise;--blinkIn:blinkIn;--flicker:flicker;--sparkGlow:sparkGlow;--infall:infall;}
#again:checked~#backup{--unfurl:unfurlB;--gather:gatherB;--ground:groundB;--threadLight:threadLightB;--shimmer:shimmerB;--blush:blushB;--starRise:starRiseB;--haloRise:haloRiseB;--blinkIn:blinkInB;--flicker:flickerB;--sparkGlow:sparkGlowB;--infall:infallB;}
@keyframes unfurlB{0%{transform:rotateY(-219deg)}100%{transform:rotateY(0deg)}}
@keyframes gatherB{0%{transform:translate3d(var(--dx),var(--dy),var(--dz)) rotateZ(var(--tilt)) scale(1.48) var(--dest);opacity:.35}40%{opacity:.63}100%{transform:translate3d(0,0,0) rotateZ(0deg) scale(1) var(--dest);opacity:1}}
@keyframes groundB{0%{transform:translateY(.533em) rotateX(79deg) scale(.46);opacity:0}75%{opacity:.85}100%{transform:translateY(.533em) rotateX(79deg) scale(1);opacity:1}}
@keyframes threadLightB{0%{opacity:0}60%{opacity:1}100%{opacity:.95}}
@keyframes shimmerB{from{opacity:.95}to{opacity:.61}}
@keyframes blushB{0%{opacity:0}100%{opacity:1}}
@keyframes starRiseB{0%{opacity:0;transform:translate(-50%,-50%) rotate(-48deg) scale(.14)}72%{opacity:1;transform:translate(-50%,-50%) rotate(4deg) scale(1.18)}100%{opacity:1;transform:translate(-50%,-50%) rotate(0deg) scale(1)}}
@keyframes haloRiseB{0%{opacity:0;transform:scale(.25)}70%{opacity:1;transform:scale(1.5)}100%{transform:scale(1);opacity:.9}}
@keyframes blinkInB{0%{opacity:0}100%{opacity:.18}}
@keyframes flickerB{0%{opacity:1}100%{opacity:.55}}
@keyframes sparkGlowB{0%,45%{opacity:.1}85%{opacity:1}100%{opacity:.41}}
@keyframes infallB{0%{opacity:.78;transform:rotate(var(--arc)) scale(1.15)}60%{opacity:.95}100%{opacity:0;transform:rotate(0deg) scale(.29)}}

/* 音乐控件独立于画布，未运行脚本时保留浏览器的播放器。 */
.sound{position:fixed;z-index:2;right:5.3vw;right:max(5.3vw,env(safe-area-inset-right));top:5.7vh;top:max(5.7dvh,env(safe-area-inset-top));display:flex;align-items:center;height:44px}
.sound audio[controls]{display:block;width:144px;height:32px;color-scheme:dark}
#music-toggle{align-items:center;gap:7px;padding:0 9px;margin-right:-9px;height:44px;cursor:pointer;border:none;background:transparent;color:#e8d6b7;font:400 clamp(12px,1.6vh,16px)/1 "Songti SC",SimSun,serif;letter-spacing:.08em;touch-action:manipulation}
#music-toggle:not([hidden]){display:flex}
#music-toggle:focus-visible{outline:1px solid #ddc591;border-radius:5px}
#music-toggle svg{height:1.45em;width:1.45em;flex:none;overflow:visible}
#music-toggle:hover,#music-toggle[aria-pressed="true"]{color:#ffe4af}
#music-toggle[aria-pressed="true"] .notes,#music-toggle[aria-pressed="false"] .bars{display:none}
.bars path{transform-origin:center;animation:chime .83s ease-in-out infinite alternate}
.bars path:nth-child(2){animation-delay:-.48s}
.bars path:nth-child(3){animation-delay:-.25s}
.bars path:nth-child(4){animation-delay:-.67s}
@keyframes chime{0%{transform:scaleY(.36)}100%{transform:scaleY(1.06)}}
@media(prefers-reduced-motion:reduce){.bars path{animation:none}}
@media(max-aspect-ratio: 11/10),(max-width:660px){
 .sound{top:0;top:calc(env(safe-area-inset-top) + max(0px,2.5dvh - 15px));right:max(6vw,env(safe-area-inset-right))}
 #music-toggle{font-size:clamp(12px,3.3vw,15px)}
 header{top:max(6.8vh,calc(env(safe-area-inset-top) + 42px));top:max(6.8dvh,calc(env(safe-area-inset-top) + 42px))}
}
@media(max-height:440px) and (min-aspect-ratio:11/10){
 .sound{top:env(safe-area-inset-top);right:max(3vw,env(safe-area-inset-right))}
 header{top:max(6.8vh,env(safe-area-inset-top))}
 .sound audio[controls]{width:86px}
}
</style>
</head>
<body>
<main>
  <input type="checkbox" id="again" aria-label="重播开场" autocomplete="off">
  <input type="checkbox" id="motion" aria-label="自动旋转">
  @@RADIOS@@
  <div id="backup" role="group" aria-label="旋转圣诞树">
    <div class="safe-sky"><div class="space" aria-hidden="true">@@LAYERS@@<span class="crown"></span><span class="spark" style="left:-0.07em;top:-0.28em;--offset:-0.0s"></span><span class="spark" style="left:0.085em;top:-0.165em;--offset:-0.74s"></span><span class="spark" style="left:-0.15em;top:-0.108em;--offset:-1.48s"></span><span class="spark" style="left:0.104em;top:0.075em;--offset:-2.2199999999999998s"></span><span class="spark" style="left:-0.2em;top:0.17em;--offset:-2.96s"></span><span class="spark" style="left:0.26em;top:0.25em;--offset:-3.7s"></span><span class="spark" style="left:0.034em;top:0.37em;--offset:-4.4399999999999995s"></span><span class="spark" style="left:-0.31em;top:0.46em;--offset:-5.18s"></span><span class="spark" style="left:0.31em;top:0.45em;--offset:-5.92s"></span><span class="spark" style="left:-0.24em;top:0.62em;--offset:-6.66s"></span><span class="spark" style="left:0.43em;top:0.58em;--offset:-7.4s"></span><span class="spark" style="left:-0.11em;top:0.26em;--offset:-8.14s"></span><span class="spark" style="left:0.18em;top:0.32em;--offset:-8.879999999999999s"></span></div>
    </div><div class="slide">@@TAPS@@</div>
  </div>
  <canvas id="night" role="img" aria-label="粉色粒子组成的立体圣诞树。移动鼠标、左右滑动或按方向键旋转，轻点画面放烟花，按 R 重播。"></canvas>
  <svg id="star" aria-hidden="true" viewBox="-50 -50 100 100">
    <defs>
      <radialGradient id="shine" cx=".49" cy=".47" r=".56">
        <stop stop-color="#fff"/><stop offset=".43" stop-color="#fffce8"/>
        <stop offset=".8" stop-color="#ffe5a1"/><stop offset="1" stop-color="#ffbf67"/>
      </radialGradient>
    </defs>
    <path d="M0 -49 11.5 -14 48 -14 18 7 29 42 0 21 -29 42 -18 7 -48 -14 -11.5 -14Z" fill="url(#shine)" stroke="#fff7dc" stroke-width="1.6" stroke-linejoin="round"/>
  </svg>
  <header>
    <h1 lang="en"><span>Merry Christmas</span></h1>
    <div class="address"><i class="rule"></i><span id="to">To: <span id="recipient">@@TO@@</span></span><i class="rule"></i></div>
  </header>
  <footer>
    <label class="replay" for="again" title="重播开场">
      <svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.55" stroke-linecap="round" stroke-linejoin="round"><path d="M4 4v6h6M4.1 9.7a8.4 8.4 0 1 1 .45 5.9"/></svg>
      <span>重播开场</span>
    </label>
    <div class="hint"><span class="words" lang="en">MOVE TO ROTATE</span><label for="motion" class="toggle"><span>开始旋转</span><span>暂停旋转</span></label>@@ARROWS@@</div>
    <span id="signed">--<span id="sender">@@FROM@@</span></span>
  </footer>
</main>
<div class="sound">
  <audio id="music" aria-label="圣诞音乐" controls loop playsinline preload="metadata" src="@@MUSIC@@"></audio>
  <button id="music-toggle" type="button" aria-controls="music" aria-label="背景音乐" aria-pressed="false" hidden>
    <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
      <g class="notes"><path d="M9 17V6l11-3v11M9 9l11-3"/><g fill="currentColor" stroke="none"><ellipse cx="6.3" cy="17.7" rx="3.7" ry="2.9" transform="rotate(-16 6.3 17.7)"/><ellipse cx="17.3" cy="14.7" rx="3.7" ry="2.9" transform="rotate(-16 17.3 14.7)"/></g></g>
      <g class="bars"><path d="M4.5 7v10"/><path d="M9.5 2v20"/><path d="M14.5 6v12"/><path d="M19.5 4v16"/></g>
    </svg>
    <span>开启音乐</span>
  </button>
</div>
<script>
'use strict';

// 自动播放可能被浏览器阻止。第一次轻触可开启音乐，手动暂停后仅按钮可继续。
(function(){
  const music=document.getElementById('music'),button=document.getElementById('music-toggle');
  if(!music.canPlayType || !music.canPlayType('audio/mpeg'))return;
  const caption=button.querySelector('span'),scene=document.querySelector('main');
  let enabled=true,started=false,resume=false;
  function display(){
    const on=!music.paused && !music.error;
    button.setAttribute('aria-pressed',String(on));
    caption.textContent=music.error?'重试音乐':on?'暂停音乐':started?'继续音乐':'开启音乐';
  }
  function play(){
    if(!enabled || document.hidden || !music.paused)return;
    try{
      const pending=music.play();
      if(pending && pending.catch)pending.catch(display);
    }catch(_){display()}
  }
  function firstTouch(){
    if(!started && !music.error)play();
  }
  function leave(){
    if(!music.paused){resume=enabled;music.pause()}
  }
  function enter(){
    if(resume || !started){resume=false;play()}
  }
  music.addEventListener('playing',()=>{started=true;display()});
  for(const name of ['play','pause','error'])music.addEventListener(name,display);
  button.addEventListener('click',()=>{
    resume=false;
    enabled=music.paused || !!music.error;
    if(!enabled)music.pause();
    else{
      if(music.error)music.load();
      play();
    }
    display();
  });
  for(const name of ['pointerup','touchend','click']){
    scene.addEventListener(name,firstTouch,{passive:true});
  }
  document.addEventListener('WeixinJSBridgeReady',firstTouch,{once:true});
  document.addEventListener('visibilitychange',()=>document.hidden?leave():enter());
  window.addEventListener('pagehide',leave);
  window.addEventListener('pageshow',enter);
  music.controls=false;
  button.hidden=false;
  display();
  play();
})();

/* 所有三维坐标都先绕中心轴旋转再投影，文字独立于画布。
   图形层将点精灵一次提交给 WebGL，浏览器禁用 WebGL 时使用相同坐标的 2D 画布。 */
const $ = s => document.querySelector(s);
const stage=$('main'), night = $('#night'), star = $('#star');
const {sin,cos,sqrt,pow,abs,min,max,PI} = Math, TAU=2*PI;
const clamp = x => min(1,max(0,x));
function smooth(a,b,x){let t=clamp((x-a)/(b-a));return t*t*(3-2*t)}
let rng=215478;
function rand(){rng=(Math.imul(rng,1664525)+1013904223)>>>0;return rng/4294967296}
const norm = () => (rand()+rand()+rand()+rand()-2)*1.732;
const reduced=matchMedia('(prefers-reduced-motion: reduce)');
let W,H,S,X,Y,R,D,headerBottom,footerTop,signatureLeft,signatureTop;
let clock=0,elapsed=0,yaw=0,aim=0,drag=null,last=0,nextBurst=0;
let gl=night.getContext('webgl',{alpha:false,antialias:false,depth:false,stencil:false,powerPreference:'low-power'});
let ctx,program,buffer,view,fx;
const data=new Float32Array(8*100000);
let cursor=0;
function initGL(){
  function shader(type,source){
    const sh=gl.createShader(type);
    gl.shaderSource(sh,source);
    gl.compileShader(sh);
    if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(sh));
    return sh;
  }
  program=gl.createProgram();
  gl.attachShader(program,shader(gl.VERTEX_SHADER,
    'attribute vec4 pos;attribute vec4 color;uniform vec3 view;varying lowp vec4 c;varying mediump float kind;varying mediump float edge;'+
    'void main(){gl_Position=vec4(2.0*pos.x/view.x-1.0,1.0-2.0*pos.y/view.y,0.,1.);'+
    'kind=pos.w;c=color;float d=pos.z*view.z;edge=0.11/max(d,1.);'+
    'gl_PointSize=kind<0.5?d*6.0:d;}'));
  gl.attachShader(program,shader(gl.FRAGMENT_SHADER,
    'precision mediump float;varying lowp vec4 c;varying mediump float kind;varying mediump float edge;'+
    'void main(){vec2 p=abs(gl_PointCoord*2.0-1.0);float r=length(p);float a;'+
    'if(kind<0.5){float core=1.0-smoothstep(0.165-edge,0.165+edge,r);'+
    'a=core*0.88+0.25*exp(-r*r*15.)+0.025*max(0.,1.-r);'+
    '}else if(kind<1.5){a=max(0.,exp(-5.8*r*r)-0.0031);'+
    '}else if(kind<2.5){float m=min(p.x,p.y);float n=max(p.x,p.y);'+
    'float ray=max(0.,1.-n);a=exp(-13.*r*r)*0.28+ray*ray*exp(-m*(23.+n*89.))*1.6;'+
    '}else{a=(1.-smoothstep(0.42,1.,r))*0.75;}'+
    'gl_FragColor=vec4(c.rgb*a*c.a,1.0);}'));
  gl.linkProgram(program);
  if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
  gl.useProgram(program);
  buffer=gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER,buffer);
  gl.bufferData(gl.ARRAY_BUFFER,data.byteLength,gl.DYNAMIC_DRAW);
  view=gl.getUniformLocation(program,'view');
  gl.blendFunc(gl.ONE,gl.ONE);
  gl.clearColor(0,0,0,1);
  // 将低分辨率的光晕叠回清晰的原图，保留每一粒星尘的轮廓。
  const quad=gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER,quad);
  gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
  const vert=shader(gl.VERTEX_SHADER,'attribute vec2 v;varying vec2 uv;void main(){uv=v*.5+.5;gl_Position=vec4(v,0.,1.);}');
  function makePass(code){
    let prog=gl.createProgram();
    gl.attachShader(prog,vert);
    gl.attachShader(prog,shader(gl.FRAGMENT_SHADER,
      'precision highp float;varying vec2 uv;uniform sampler2D source;uniform sampler2D light;uniform vec2 stepUV;'+
      'vec3 get(vec2 d){return texture2D(source,uv+stepUV*d).rgb;}void main(){'+code+'}'));
    gl.linkProgram(prog);
    if(!gl.getProgramParameter(prog,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(prog));
    gl.useProgram(prog);
    gl.uniform1i(gl.getUniformLocation(prog,'source'),0);
    gl.uniform1i(gl.getUniformLocation(prog,'light'),1);
    return {prog,v:gl.getAttribLocation(prog,'v'),step:gl.getUniformLocation(prog,'stepUV')};
  }
  const shrink=makePass('gl_FragColor=vec4((get(vec2(-1.,-1.))+get(vec2(-1.,1.))+get(vec2(1.,-1.))+get(vec2(1.,1.)))*.25,1.);');
  const blur=makePass(
    'vec3 s=get(vec2(0.))*.19;'+
    's+=(get(vec2(-1.38))+get(vec2(1.38)))*.263;'+
    's+=(get(vec2(-3.34))+get(vec2(3.34)))*.109;'+
    's+=(get(vec2(-5.28))+get(vec2(5.28)))*.033;gl_FragColor=vec4(s,1.);');
  const combine=makePass(
    'vec3 a=get(vec2(0.));vec3 b=texture2D(light,uv).rgb;'+
    'gl_FragColor=vec4(a+(1.-a)*b*vec3(.89,.73,.94),1.);');
  function target(){
    let tex=gl.createTexture(),f=gl.createFramebuffer();
    gl.bindTexture(gl.TEXTURE_2D,tex);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
    gl.bindFramebuffer(gl.FRAMEBUFFER,f);
    gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,tex,0);
    return {tex,f};
  }
  const full=target(),a=target(),b=target();
  function fit(){
    for(const out of [full,a,b]){
      const div=out===full?1:min(7,max(2,Math.round(night.height/205)));
      out.w=Math.ceil(night.width/div);out.h=Math.ceil(night.height/div);
      gl.bindTexture(gl.TEXTURE_2D,out.tex);
      gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,out.w,out.h,0,gl.RGBA,gl.UNSIGNED_BYTE,null);
    }
  }
  function pass(set,src,dest,sx,sy){
    gl.useProgram(set.prog);
    gl.bindFramebuffer(gl.FRAMEBUFFER,dest?dest.f:null);
    gl.viewport(0,0,(dest||full).w,(dest||full).h);
    gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,src.tex);
    gl.uniform2f(set.step,sx,sy);
    gl.enableVertexAttribArray(set.v);
    gl.vertexAttribPointer(set.v,2,gl.FLOAT,false,0,0);
    gl.drawArrays(gl.TRIANGLES,0,3);
    gl.disableVertexAttribArray(set.v);
  }
  fx={fit,full,finish(){
    gl.disable(gl.BLEND);gl.bindBuffer(gl.ARRAY_BUFFER,quad);
    pass(shrink,full,a,.25/a.w,.25/a.h);
    pass(blur,a,b,1/a.w,0);
    pass(blur,b,a,0,1/a.h);
    gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,a.tex);
    pass(combine,full,null,0,0);
  }};
}
if(gl){
  initGL();
  night.addEventListener('webglcontextlost',e=>{e.preventDefault();stage.classList.remove('live')});
  night.addEventListener('webglcontextrestored',()=>{initGL();resize();request()});
}else ctx=night.getContext('2d',{alpha:false});
const palette=[
  0xb52459,0xfe4d8d,0xff86b0,0xffb8d5,0xffdee9,0xffaf51,0xffe299,0xfff1cd,0xff82be,
  0xdae7ff,0x9caeff,0xc768ad,0xf53280,0xff6858,0xff9cc3,0xfcfaff,0xf770dc,0x782955
];
const colors=palette.map(v=>[(v>>16)/255,(v>>8&255)/255,(v&255)/255]);
function point(x,y,d,k,a,kind=0){
  if(a<.004 || x<0 || x>W || y<0 || y>H || cursor>=data.length)return;
  if(y>signatureTop-9 && x>signatureLeft-9)a*=.05;
  if(kind===0&&d*D<1.14){a*=d*D/1.14;d=1.14/D}
  let i=cursor,c=colors[k];
  data[i++]=x;data[i++]=y;data[i++]=d;data[i++]=kind;
  data[i++]=c[0];data[i++]=c[1];data[i++]=c[2];data[i]=min(1.6,a);cursor+=8;
}
const cache=new Map();
function sprite(rgb,type){
  const key=rgb+type*0x1000000;
  if(cache.has(key))return cache.get(key);
  const sheet=document.createElement('canvas');
  sheet.width=sheet.height=96;
  const c=sheet.getContext('2d'),fill='#'+rgb.toString(16).padStart(6,'0');
  const g=c.createRadialGradient(48,48,0,48,48,48);
  for(let [p,a] of [
      [[0,1],[.135,1],[.19,.17],[.36,.05],[1,0]],
      [[0,1],[.3,.55],[.66,.065],[1,0]],
      [[0,.95],[.15,.26],[.44,.06],[1,0]],
      [[0,1],[.54,.75],[1,0]]][type]){
    g.addColorStop(p,fill+Math.round(a*255).toString(16).padStart(2,'0'));
  }
  c.fillStyle=g;c.fillRect(0,0,96,96);
  if(type===2){
    c.translate(48,48);c.beginPath();
    for(let i=0;i<4;i++){c.lineTo(47,0);c.lineTo(2.5,2.5);c.rotate(PI/2)}
    c.fillStyle=fill;c.fill();
  }
  cache.set(key,sheet);return sheet;
}
function paint(){
  if(gl){
    gl.useProgram(program);
    gl.bindFramebuffer(gl.FRAMEBUFFER,fx.full.f);
    gl.enable(gl.BLEND);
    gl.bindBuffer(gl.ARRAY_BUFFER,buffer);
    for(const [name,offset] of [['pos',0],['color',16]]){
      let loc=gl.getAttribLocation(program,name);
      gl.enableVertexAttribArray(loc);
      gl.vertexAttribPointer(loc,4,gl.FLOAT,false,32,offset);
    }
    gl.viewport(0,0,night.width,night.height);
    gl.clear(gl.COLOR_BUFFER_BIT);
    gl.uniform3f(view,W,H,D);
    gl.bufferSubData(gl.ARRAY_BUFFER,0,data.subarray(0,cursor));
    gl.drawArrays(gl.POINTS,0,cursor/8);
    fx.finish();
  }else{
    ctx.setTransform(D,0,0,D,0,0);ctx.globalAlpha=1;
    ctx.globalCompositeOperation='source-over';ctx.fillStyle='#000';ctx.fillRect(0,0,W,H);
    ctx.globalCompositeOperation='lighter';
    for(let i=0;i<cursor;i+=8){
      const type=data[i+3],size=data[i+2]*(type===0?6:1);
      const color=Math.round(255*data[i+4])*65536+Math.round(255*data[i+5])*256+Math.round(255*data[i+6]);
      ctx.globalAlpha=min(1,data[i+7]*1.15);
      ctx.drawImage(sprite(color,type),data[i]-size/2,data[i+1]-size/2,size,size);
    }
  }
  cursor=0;
}

// 树与光环共享以树高为单位的三维空间。近景沿屏幕向下偏移，保留俯视深度。
let tree=[],spiral=[],disk=[],snow=[],bursts=[];
function populate(){
  let raw=atob($('#geometry').textContent.trim());
  let b=new DataView(Uint8Array.from(raw,c=>c.charCodeAt(0)).buffer);
  for(let n=0;n<b.byteLength;n+=9){
    let x=b.getInt16(n,true)/28000,y=b.getInt16(n+2,true)/28000,z=b.getInt16(n+4,true)/28000;
    let size=b.getUint8(n+6)/100,k=b.getUint8(n+7),a=b.getUint8(n+8)/185;
    if(!gl && k<5 && rand()<.59)continue;
    let p=rand()*TAU,f=rand(),r=.68+rand()*1.52;
    let theta=rand()*TAU;
    tree.push({x,y,z,size,k,a,p,speed:1+rand()*2.7,
      light:k>=5 && size>.32,gleam:rand()<(k>=5?.31:.0028),
      dx:r*cos(theta),dz:r*sin(theta),dy:(rand()-.5)*2.9,delay:f,
      tint:[2,3,5,8,9,10,14,15][Math.floor(rand()*8)]});
  }
  for(let i=0;i<(gl?7900:3400);i++){
    let u=rand(),path=rand(),side=path<.50?0:path<.69?1:path<.85?-1:2;
    const s=path<.19?.0012:side===2?.019:.003;
    const k=side===-1?3:side===1?14:(rand()<.53?5:rand()<.72?6:7);
    spiral.push({u,side,dx:s*norm(),dy:s*norm(),size:.1+.25*rand()**3,p:rand()*TAU,k,flash:rand()<.009});
  }
  for(let i=0;i<(gl?12000:4400);i++){
    const v=rand(),band=v<.33?0:v<.67?1:v<.91?2:3;
    let p=rand()*TAU;
    let r=[.526,.48,.571,.58][band]+norm()*[.008,.074,.023,.105][band];
    disk.push({r,p,band,y:norm()*[.0021,.012,.004,.02][band],
      k:rand()<.10?6:rand()<.45?3:rand()<.89?12:8,
      size:.10+.32*rand()**4,phase:rand()*TAU,flash:rand()<.008});
  }
  for(let i=0;i<1400;i++){
    let d=rand(),f=rand();
    snow.push({x:rand(),y:rand(),size:d<.92?.55+1.65*d**3:2+rand()*4,
      speed:.008+rand()*.015+.019*d*d,p:rand()*TAU,
      a:.32+rand()*.57,k:f<.47?15:f<.62?6:f<.84?9:3,
      star:rand()<.048,blur:d>=.92});
  }
}
function resize(){
  let bounds=$('main').getBoundingClientRect();
  W=bounds.width;H=bounds.height;
  if(!W||!H)return;
  D=min(devicePixelRatio||1,gl?2:1.5,Math.sqrt(4800000/(W*H)));
  night.width=Math.round(W*D);night.height=Math.round(H*D);
  if(gl)fx.fit();
  X=W*.5;
  headerBottom=$('header').getBoundingClientRect().bottom;
  footerTop=$('footer').getBoundingClientRect().top;
  const label=$('#signed').getBoundingClientRect();
  signatureLeft=label.left;signatureTop=label.top;
  const top=headerBottom+.026*H,bottom=footerTop-.034*H;
  S=min((bottom-top)/1.21,W*1.54);
  R=min(S*1.016,W*.845);
  Y=(bottom+top)/2-.52*S;
  star.style.width=(S*.071)+'px';
  star.style.top=(Y-.037*S)+'px';
}
function fall(t){
  let number=min(snow.length,Math.floor(W*H/2570)+77);
  let scale=min(1.9,max(.77,S/460));
  for(let i=0;i<number;i++){
    let s=snow[i];
    let u=(s.y+t*s.speed)%1;
    let x=(s.x*W+sin(s.p+t*.54+u*3)*13*scale+W)%W,y=u*H;
    let guard=max(smooth(.32,.52,abs(x-X)/W),smooth(headerBottom-12,headerBottom+28,y));
    guard*=max(smooth(.21,.42,abs(x-X)/W),1-smooth(footerTop-22,footerTop+9,y));
    let v=s.a*(.83+.24*sin(t*1.72+s.p))*(.12+.88*guard),d=s.size*scale*1.08;
    if(s.blur){
      point(x,y,d,s.k,v*.46,3);
      point(x,y,d*3,s.k,v*.095,1);
    }else{
      point(x,y,d,s.k,v);
      if(s.star)point(x,y,(6+d*4)*scale,s.k,v*.95,2);
    }
  }
}
function crown(t,appear){
  const y=Y-.037*S;
  const pulse=.75+.18*sin(3*t)+.065*cos(5.1*t)+.2*pow(max(0,sin(t*2.1)),14);
  star.style.opacity=String(appear);
  star.style.filter='drop-shadow(0 0 '+(S*.014*pulse)+'px rgba(255,202,108,.95))';
  star.style.transform='translate(-50%,-50%) scale('+(appear*(.99+.022*sin(t*2.8)))+')';
  point(X,y,.27*S,5,.23*appear*pulse,1);
  point(X,y,.14*S,6,.42*appear*pulse,1);
  point(X,y,.179*S,6,.76*appear*pulse,2);
}
function fir(t,time,angle){
  const st=sin(angle),ct=cos(angle);
  const unit=S/60*sqrt(R/S)*.98;
  const intro=time<5.55,solid=smooth(.6,4.9,time),unitX=max(S,W*.56);
  const drift=angle*.075,sd=sin(drift),cd=cos(drift);
  let glow=solid*(.9+.1*sin(t*1.44));
  for(let j=0;j<13;j++){
    let f=(j+1)/14;
    point(X,Y+S*f,S*(.185+.53*f),17,.046*glow,1);
  }
  for(let i=0;i<tree.length;i++){
    const b=tree[i];
    let u=0;
    if(intro){
      const f=clamp((time-.46*b.delay)/(2.57+2.36*b.delay-.80*b.y));
      u=(1-f)*(1-f)*(1+1.67*f);
    }
    let x=b.x*ct-b.z*st,z=b.z*ct+b.x*st;
    let xx=X+x*R,yy=Y+S*(b.y+.138*z);
    let a=b.a,k=b.k;
    if(u>0){
      const offset=b.dx*cd-b.dz*sd,bend=.49*(1-u);
      xx+=u*(offset-b.dy*bend)*unitX;
      yy+=u*(b.dy+offset*bend)*S;
      if(xx<0||xx>W||yy<0||yy>H)continue;
      let reserve=max(smooth(.36,.49,abs(xx-X)/W),smooth(headerBottom,headerBottom+H*.09,yy));
      reserve*=max(smooth(.12,.41,abs(xx-X)/W),1-smooth(footerTop-H*.055,footerTop,yy));
      a*=reserve*(1-.67*sqrt(u));
      if(u>.12+b.size*.22)k=b.tint;
    }
    const depth=clamp(.5+z/(.035+.78*b.y));
    const wave=.5+.5*sin(b.p+t*b.speed);
    const bright=pow(wave,7);
    a*=(.54+.34*wave+.37*bright)*(.19+.97*depth+u*.68);
    a*=.60+.40*smooth(0,.46,b.y);
    let diameter=unit*b.size*(.72+.43*depth+.14*bright);
    if(!gl && k<5)diameter*=1.23;
    point(xx,yy,diameter,k,a);
    if(b.light){
      point(xx,yy,diameter*5.4,k,a*.22,1);
      point(xx,yy,diameter*.60,7,a*.82);
    }
    if(b.gleam){
      const intensity=(.30+1.16*bright)*a;
      point(xx,yy,diameter*(4.7+7.1*bright),k<6?6:7,intensity,2);
    }
  }
}
function garland(t,time,angle){
  const reveal=smooth(4.8,7.95,time);
  if(!reveal)return;
  let rotation=-angle+.069*t+2.26;
  const unit=S*.0153*sqrt(R/S);
  for(let i=0;i<spiral.length;i++){
    const q=spiral[i];
    let u=(q.u+t*.041)%1;
    if(u>reveal)continue;
    const h=1-u,f=.25+.75*h,near=q.side===2?0:q.side;
    let phi=rotation-TAU*4.20*u;
    let wobble=sin(u*46-t*1.57+.6);
    const r=(.009+.43*pow(h,.94))+q.dx*f+.012*near*wobble;
    let z=cos(phi),x=sin(phi);
    let y=.028+.965*h+(.202*z+.025*sin(2*phi+1.4))*r
          +near*(.022*wobble+.006)*f+q.dy*f;
    const xx=X+R*x*r,yy=Y+y*S;
    const d=clamp(.5+z*.65);
    const sparkle=.5+.5*sin(t*3.0+q.p);
    const hot=pow(.5+.5*cos(31*u-4.6*t),7);
    let a=(.105+.895*d)*(.54+.37*sparkle+.64*hot);
    a*=smooth(0,.028,u)*smooth(0,.10,h)*(q.side===0?.90:.67);
    a*=.55+.45*smooth(.07,.65,h);
    if(reveal<1)a*=1+1.2*smooth(reveal-.033,reveal,u);
    const size=q.size*unit*(.73+.33*d)*(.8+.2*f);
    point(xx,yy,size,q.k,a);
    if((i&7)===0)point(xx,yy,S*.043,q.k,.041*a,1);
    if(q.flash)point(xx,yy,S*(.02+hot*.054),7,a*(.6+hot),2);
  }
}
function galaxy(t,time){
  const open=smooth(2.7,5.4,time);
  if(open===0)return;
  const unit=max(.015*S,5.4), base=1.032;
  for(let i=0;i<disk.length;i++){
    let q=disk[i];
    const p=q.p+t*(q.band===2?.24:.42)+q.r*3;
    const diffuse=(q.phase/TAU+t*.145)%1;
    let r=q.r+.025*sin(p*2+t*.59+q.band*1.45)+.007*sin(3*p+t+q.band);
    let outer=q.band===3;
    if(outer)r=.32+.408*diffuse+.04*sin(4*p);
    r*=.65+.35*open;
    const z=r*cos(p),x=r*sin(p);
    const yy=Y+S*(base+q.y+.131*z+.011*sin(2*p+q.r*8+t*.5));
    const xx=X+x*R;
    const pulse=.5+.5*sin(q.phase+t*2.3);
    let a=(.27+.30*pulse+.36*pulse**8)*open*(.62+.62*clamp(.5+z));
    a*=outer?sin(PI*diffuse):q.band===2?.49:1;
    a*=(.74+.26*sin(p*2+q.band+.5*t))*R/S;
    point(xx,yy,q.size*unit,q.k,a);
    if((i&7)===0)point(xx,yy,S*.06,12,a*.048,1);
    if(q.flash)point(xx,yy,S*(.018+.032*pulse),3,a,2);
  }
}

// 在空白的夜空中绽放，按三维球面初速度、空气阻力和重力计算星火的轨迹。
function blossom(x,y,manual=false){
  if(bursts.length>5)bursts.shift();
  let k=[[5,6,7],[12,3,5],[10,9,15],[8,14,6],[11,16,7]][Math.floor(rand()*5)];
  let count=manual?126:112;
  let sparks=[];
  for(let i=0;i<count;i++){
    const a=TAU*i*.61803398875,v=i*2/count-1;
    const speed=sqrt(1-v*v)*(.65+.47*rand());
    sparks.push({x:sin(a)*speed,y:cos(a)*speed,phase:rand()*TAU,life:1.32+rand()*.88,
      k:k[rand()<.25?2:i%2],size:.11+rand()*.21});
  }
  bursts.push({x:x/W,y:y/H,start:clock,sparks,
    radius:min(.216*S,(manual?.3:.167)*W)*(.89+.30*rand()),manual});
}
function fireworks(t){
  bursts=bursts.filter(b=>t-b.start<2.45);
  for(let b of bursts){
    let x=b.x*W,y=b.y*H,age=t-b.start,r=b.radius;
    point(x,y,r*.77,b.sparks[0].k,.34*max(0,1-3*age),1);
    for(let q of b.sparks){
      for(let i=0;i<(gl?13:5);i++){
        let f=age-i*.025;
        if(f<0||f>q.life)continue;
        let u=r*(1-Math.exp(-2.12*f));
        let fade=1-smooth(.23,q.life,f);
        let alpha=(i===0?1.4:.55-i*.042)*fade*(.83+.24*sin(f*9+q.phase));
        const xx=x+q.x*u,yy=y+q.y*u+r*.186*f*f;
        let protection=max(smooth(.29,.467,abs(xx-X)/W),smooth(headerBottom-6,headerBottom+26,yy));
        protection*=max(smooth(.19,.36,abs(xx-X)/W),1-smooth(footerTop-15,footerTop+4,yy));
        let d=max(.019*S,6)*q.size;
        point(xx,yy,d*(1-i*.051),q.k,alpha*protection);
        if(i===0)point(xx,yy,6*d,q.k,.22*alpha*protection,1);
      }
    }
  }
}
function draw(){
  const t=clock,p=elapsed;
  const spin=TAU*smooth(0,5.1,p);
  const angle=spin+yaw+.326*max(0,t-5.1);
  fall(t);
  fireworks(t);
  galaxy(t,p);
  fir(t,p,angle);
  garland(t,p,angle);
  crown(t,smooth(3.55,4.94,p));
  paint();
  if(!stage.classList.contains('live') && (ctx || (gl && !gl.isContextLost() && gl.getError()===gl.NO_ERROR))){
    stage.classList.add('live');
  }
}
function frame(ms){
  const dt=last?min(.1,(ms-last)*.001):0;
  last=ms;
  const paused=document.hidden;
  if(!paused){
    if((!reduced.matches || motion.checked)||elapsed<8){
      elapsed+=dt;clock+=dt;
      if(clock>=nextBurst && (!reduced.matches || motion.checked)){
        let margin=min(.235*W,(X-.25*R)*.62);
        let x=margin*(.76+.48*rand());
        blossom(rand()<.5?x:W-x,Y+S*(.08+.48*rand()));
        nextBurst=clock+3.5+rand()*4.6;
      }
    }else if(bursts.length)clock+=dt;
    yaw+=(aim-yaw)*(1-Math.exp(-dt*5.7));
    try{draw()}catch(e){stage.classList.remove('live');console.warn(e);return}
  }
  if((!reduced.matches || motion.checked) || elapsed<8 || bursts.length || abs(aim-yaw)>.0001)request();
}
let pending=false;
function request(){
  if(pending)return;pending=true;
  requestAnimationFrame(ms=>{pending=false;frame(ms)});
}
function start(){
  elapsed=0;clock=0;last=0;
  bursts.length=0;nextBurst=6.9+rand()*2.3;
  yaw=aim=0;radioIndex=0;mouseX=null;$("#r0").checked=true;request();
}
// 原生单选控件也能独立改变 CSS 树的角度。互动模式将同一操作应用于粒子模型。
let radioIndex=0,mouseX=null;
const motion=$('#motion');
$('#again').addEventListener('change',start);
motion.addEventListener('change',()=>{last=0;request()});
stage.addEventListener('change',e=>{
  if(!e.target.classList.contains('rot'))return;
  let i=Number(e.target.id.slice(1)),step=(i-radioIndex+12)%8-4;
  radioIndex=i;mouseX=null;
  aim-=step*TAU/8;request();
});
night.addEventListener('pointerdown',e=>{
  if(e.isPrimary===false)return;
  if(night.setPointerCapture)try{night.setPointerCapture(e.pointerId)}catch(_){}
  drag={x:e.clientX,y:e.clientY,start:aim,id:e.pointerId,time:performance.now()};
});
night.addEventListener('pointermove',e=>{
  if(e.isPrimary===false)return;
  if(drag){
    aim=drag.start-(e.clientX-drag.x)/min(W,H)*TAU;
  }else if(e.pointerType==='mouse'){
    if(mouseX!==null)aim-=(e.clientX-mouseX)/W*TAU;
    else if(radioIndex===0 && abs(aim)<.0001)aim-=(e.clientX/W-.5)*TAU;
    mouseX=e.clientX;
  }
  request();
});
night.addEventListener('pointerup',e=>{
  if(!drag||e.pointerId!==drag.id)return;
  if(Math.hypot(e.clientX-drag.x,e.clientY-drag.y)<8&&performance.now()-drag.time<600){
    blossom(e.clientX,e.clientY,true);
  }
  mouseX=e.clientX;drag=null;request();
});
night.addEventListener('lostpointercapture',()=>{drag=null});
night.addEventListener('pointercancel',()=>{drag=null});
night.addEventListener('pointerleave',()=>{mouseX=null});
if(!window.PointerEvent){
  let origin=null;
  night.addEventListener('touchstart',e=>{
    let p=e.touches[0];origin={x:p.clientX,y:p.clientY,a:aim};
  },{passive:true});
  night.addEventListener('touchmove',e=>{
    if(!origin)return;
    e.preventDefault();let dx=e.touches[0].clientX-origin.x;
    aim=origin.a-dx/min(W,H)*TAU;request();
  },{passive:false});
  night.addEventListener('touchend',e=>{
    let p=e.changedTouches[0];
    if(origin&&Math.hypot(p.clientX-origin.x,p.clientY-origin.y)<8)blossom(p.clientX,p.clientY,true);
    origin=null;request();
  });
}
addEventListener('keydown',e=>{
  if((e.key==='ArrowLeft'||e.key==='ArrowRight'))e.preventDefault();
  if(e.metaKey || e.ctrlKey || e.altKey)return;
  if(e.key==='ArrowLeft')aim+=.4;
  if(e.key==='ArrowRight')aim-=.4;
  if(e.key.toLowerCase()==='r')start();
  request();
});
addEventListener('resize',()=>{resize();request()});
document.addEventListener('visibilitychange',()=>{last=0;request()});
if(reduced.addEventListener)reduced.addEventListener('change',request);else if(reduced.addListener)reduced.addListener(request);
addEventListener('DOMContentLoaded',()=>{
  populate();resize();start();
  if(document.fonts)document.fonts.ready.then(()=>{resize();request()});
});
</script>
<!-- 三维粒子坐标数据，Python 自动生成。 -->
<script type="application/octet-stream" id="geometry">@@TREE@@</script>
<style>
@font-face{font-family:"Cormorant Garamond";font-style:normal;font-weight:300 700;src:url(data:font/woff2;base64,@@REGULAR@@) format('woff2');font-display:swap}
@font-face{font-family:"Cormorant Garamond";font-style:italic;font-weight:300 700;src:url(data:font/woff2;base64,@@ITALIC@@) format('woff2');font-display:swap}
/*
@@OFL@@
*/
</style>
</body>
</html>

'''
# 内嵌字体与许可。无需访问网络。
LICENSE = """Copyright 2015 the Cormorant Project Authors (github.com/CatharsisFonts/Cormorant)

This Font Software is licensed under the SIL Open Font License, Version 1.1.
This license is copied below, and is also available with a FAQ at:
https://scripts.sil.org/OFL


-----------------------------------------------------------
SIL OPEN FONT LICENSE Version 1.1 - 26 February 2007
-----------------------------------------------------------

PREAMBLE
The goals of the Open Font License (OFL) are to stimulate worldwide
development of collaborative font projects, to support the font creation
efforts of academic and linguistic communities, and to provide a free and
open framework in which fonts may be shared and improved in partnership
with others.

The OFL allows the licensed fonts to be used, studied, modified and
redistributed freely as long as they are not sold by themselves. The
fonts, including any derivative works, can be bundled, embedded,
redistributed and/or sold with any software provided that any reserved
names are not used by derivative works. The fonts and derivatives,
however, cannot be released under any other type of license. The
requirement for fonts to remain under this license does not apply
to any document created using the fonts or their derivatives.

DEFINITIONS
"Font Software" refers to the set of files released by the Copyright
Holder(s) under this license and clearly marked as such. This may
include source files, build scripts and documentation.

"Reserved Font Name" refers to any names specified as such after the
copyright statement(s).

"Original Version" refers to the collection of Font Software components as
distributed by the Copyright Holder(s).

"Modified Version" refers to any derivative made by adding to, deleting,
or substituting -- in part or in whole -- any of the components of the
Original Version, by changing formats or by porting the Font Software to a
new environment.

"Author" refers to any designer, engineer, programmer, technical
writer or other person who contributed to the Font Software.

PERMISSION & CONDITIONS
Permission is hereby granted, free of charge, to any person obtaining
a copy of the Font Software, to use, study, copy, merge, embed, modify,
redistribute, and sell modified and unmodified copies of the Font
Software, subject to the following conditions:

1) Neither the Font Software nor any of its individual components,
in Original or Modified Versions, may be sold by itself.

2) Original or Modified Versions of the Font Software may be bundled,
redistributed and/or sold with any software, provided that each copy
contains the above copyright notice and this license. These can be
included either as stand-alone text files, human-readable headers or
in the appropriate machine-readable metadata fields within text or
binary files as long as those fields can be easily viewed by the user.

3) No Modified Version of the Font Software may use the Reserved Font
Name(s) unless explicit written permission is granted by the corresponding
Copyright Holder. This restriction only applies to the primary font name as
presented to the users.

4) The name(s) of the Copyright Holder(s) or the Author(s) of the Font
Software shall not be used to promote, endorse or advertise any
Modified Version, except to acknowledge the contribution(s) of the
Copyright Holder(s) and the Author(s) or with their explicit written
permission.

5) The Font Software, modified or unmodified, in part or in whole,
must be distributed entirely under this license, and must not be
distributed under any other license. The requirement for fonts to
remain under this license does not apply to any document created
using the Font Software.

TERMINATION
This license becomes null and void if any of the above conditions are
not met.

DISCLAIMER
THE FONT SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO ANY WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT
OF COPYRIGHT, PATENT, TRADEMARK, OR OTHER RIGHT. IN NO EVENT SHALL THE
COPYRIGHT HOLDER BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY,
INCLUDING ANY GENERAL, SPECIAL, INDIRECT, INCIDENTAL, OR CONSEQUENTIAL
DAMAGES, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING
FROM, OUT OF THE USE OR INABILITY TO USE THE FONT SOFTWARE OR FROM
OTHER DEALINGS IN THE FONT SOFTWARE.
"""
REGULAR = (
    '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'
)
ITALIC = (
    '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'
)
if __name__ == '__main__':
    main()
