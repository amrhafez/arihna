"""Drawn parts of the city, Ramadan and country pages (7 Dec 2026).

- sky(): today's sky band. The sun's real path from Shurooq (east, left) to Maghrib (west, right), Fajr below the
  eastern horizon and Isha below the western one. Never mirrored: in Arabic the sun still rises on the left.
  Mint marks the next prayer, gold the one whose time it is now; past marks are dimmed. No words on the sky.
  Drawn by a small inline script from the page's own times; nothing is sent anywhere. Respects reduced motion.
- dial(az): the Qibla bearing from true north, as a still dial (north up in both languages).
- dusk(): the Ramadan scene, the moment of iftar: the sun just set in the west, a young crescent, first stars.
"""
import math

CSS = """
.sky{position:relative;margin:18px -6px 0;height:150px;border-radius:22px;overflow:hidden;background:linear-gradient(180deg,#132447,#1B2F57 60%,#2a3d63);box-shadow:inset 0 0 0 1px rgba(255,255,255,.06)}
.sky svg{position:absolute;inset:0;width:100%;height:100%;display:block}
.sky .g{transition:opacity 1.2s ease}
@media (min-width:620px){.sky{height:190px;margin:22px 0 0}}
.dial{flex:none;width:86px;height:86px}
.card.q{display:flex;gap:16px;align-items:center}.card.q>div{min-width:0}
.scene{position:relative;margin:-28px -22px 20px;aspect-ratio:400/230;max-height:300px;width:calc(100% + 44px);overflow:hidden;-webkit-mask-image:linear-gradient(#000 calc(100% - 48px),transparent);mask-image:linear-gradient(#000 calc(100% - 48px),transparent)}
.scene svg{position:absolute;inset:0;width:100%;height:100%}

.hero.ram{background:linear-gradient(180deg,#0B1630 0%,#132447 60%,#1B2F57 100%);box-shadow:inset 0 0 0 1px rgba(246,195,91,.18)}
.hero.ph{padding:0;background:#0F1A2C}
.hero.ph .art{position:relative;height:210px;background-size:cover;background-position:center 45%}
.hero.ph .art::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(15,26,44,0) 35%,rgba(15,26,44,.6) 72%,#0F1A2C 100%)}
.hero.ph .tx{position:relative;padding:0 22px 22px;margin-top:-58px}
.hero.ph .tx img.fl{width:30px;height:21px;border-radius:4px;box-shadow:0 0 0 1px rgba(255,255,255,.25);margin-bottom:10px;display:block}
@media (min-width:620px){.hero.ph .art{height:280px}}@media (min-width:1024px){.hero.ph .art{background-position:center 30%}}
.times li{transition:background-color .3s ease,box-shadow .3s ease,opacity .3s ease}
.times li.past b{opacity:.55}.times li.past .n,.times li.past small{opacity:.78}
.times li.nw{background:rgba(246,195,91,.12);box-shadow:inset 0 0 0 1px rgba(246,195,91,.45)}.times li.nw .n{color:var(--sun)}
.ccards{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
@media (min-width:620px){.ccards{grid-template-columns:repeat(3,minmax(0,1fr))}}
.ccards a{display:block;padding:14px 14px 12px;border-radius:18px;text-decoration:none;background:var(--ink2);box-shadow:inset 0 0 0 1px var(--line);transition:transform 160ms cubic-bezier(.23,1,.32,1),box-shadow .2s}
.ccards a:hover{box-shadow:inset 0 0 0 1px rgba(255,255,255,.2)}.ccards a:active{transform:scale(.98)}
.ccards b{display:block;font-weight:500;font-size:15.5px}.ccards span{display:block;margin-top:2px;font-size:13px;color:var(--muted)}
.ccards em{display:block;margin-top:8px;font-style:normal;font-size:13.5px;color:var(--fg2);font-variant-numeric:tabular-nums}
@media (prefers-reduced-motion:reduce){.sky .g,.times li,.ccards a{transition:none}}
"""

# Sky palettes by the part of the day: [top, middle, low] colours
SKY_JS = r"""
(function(){var P={night:["#060d1c","#0c1a33","#162a4c"],dawn:["#13244a","#3d4f7c","#d99a76"],day:["#1d4f82","#3f7fb2","#8fc0de"],gold:["#21406e","#5f6f95","#e3a979"],dusk:["#0e1a38","#2b2f58","#a35d5f"]};
var NS="http://www.w3.org/2000/svg";
function el(n,a){var e=document.createElementNS(NS,n);for(var k in a)e.setAttribute(k,a[k]);return e}
window.__sky=function(t,m,nx,now){window.__skyA=[t,m,nx,now];var box=document.getElementById("sky");if(!box)return;var H=150,W=Math.max(220,Math.round(box.clientWidth/Math.max(1,box.clientHeight)*H)),HZ=118,X0=Math.round(W*.13),X1=Math.round(W*.87),TOP=24;
 var ph=m<t[0]||m>=t[5]+30?"night":m<t[1]?"dawn":m<t[3]?"day":m<t[4]?"gold":"dusk";var c=P[ph];
 var day=t[4]-t[1];function fx(v){return X0+(X1-X0)*(v-t[1])/day}
 function fy(v){var f=(v-t[1])/day;if(f>=0&&f<=1)return HZ-(HZ-TOP)*Math.sin(Math.PI*f);var d=f<0?-f:f-1;return HZ+Math.min(10,4+(HZ-TOP)*Math.sin(Math.PI*Math.min(d,.5))*.25)}
 var s=el("svg",{viewBox:"0 0 "+W+" "+H,preserveAspectRatio:"none","aria-hidden":"true"});
 var d=el("defs",{}),g=el("linearGradient",{id:"skg",x1:0,y1:0,x2:0,y2:1});[[0,c[0]],[.62,c[1]],[1,c[2]]].forEach(function(x){g.appendChild(el("stop",{offset:x[0],"stop-color":x[1]}))});d.appendChild(g);
 var sg=el("radialGradient",{id:"sng"});[[0,"#FFE7A8",.9],[.25,"#F6C35B",.45],[1,"#F6A55B",0]].forEach(function(x){sg.appendChild(el("stop",{offset:x[0],"stop-color":x[1],"stop-opacity":x[2]}))});d.appendChild(sg);s.appendChild(d);
 s.appendChild(el("rect",{width:W,height:H,fill:"url(#skg)"}));
 if(ph==="night"||ph==="dusk"){var ns=ph==="dusk"?Math.round(38*Math.max(.15,Math.min(1,(m-t[4])/(t[5]+30-t[4])))):38;for(var i=0;i<ns;i++){var x=(i*97.31)%W,y=(i*53.77)%(HZ-30)+6;s.appendChild(el("circle",{cx:x.toFixed(1),cy:y.toFixed(1),r:i%7?.6:1,fill:"#fff",opacity:(ph==="dusk"?.35:.75)*(.4+(i%5)/8)}))}}
 /* the path: full arc by day, faint by night */
 var p="";for(var k=0;k<=40;k++){var v=t[1]+day*k/40;p+=(k?"L":"M")+fx(v).toFixed(1)+" "+fy(v).toFixed(1)}
 s.appendChild(el("path",{d:p,fill:"none",stroke:ph==="night"?"rgba(255,255,255,.18)":"rgba(255,255,255,.38)","stroke-width":1.4,"stroke-dasharray":"0.1 5","stroke-linecap":"round"}));
 /* the sun at its place, while it is up */
 if(m>t[1]&&m<t[4]){var sx=fx(m),sy=fy(m);s.appendChild(el("circle",{cx:sx,cy:sy,r:26,fill:"url(#sng)",class:"g"}));s.appendChild(el("circle",{cx:sx,cy:sy,r:8.5,fill:"#FFE29A"}))}
 /* land */
 s.appendChild(el("path",{d:"M0 "+(HZ+2)+" Q"+W/4+" "+(HZ-6)+" "+W/2+" "+(HZ+1)+" T"+W+" "+(HZ-3)+" V"+H+" H0Z",fill:"#0f1c25"}));
 s.appendChild(el("path",{d:"M0 "+(HZ+14)+" Q"+W/3+" "+(HZ+6)+" "+W*.64+" "+(HZ+15)+" T"+W+" "+(HZ+10)+" V"+H+" H0Z",fill:"#0a141b"}));
 /* the five prayers as marks; Shurooq is not a prayer and gets none */
 [0,2,3,4,5].forEach(function(j){var x=fx(t[j]),y=fy(t[j]);if(j===0)x=Math.max(22,x);if(j===5)x=Math.min(W-22,x);
  var isN=j===nx,isW=j===now,past=m>=t[j]&&!isW&&!isN;var f=isW?"#F6C35B":isN?"#8ACFBF":"#F1F5F4";
  if(isN||isW)s.appendChild(el("circle",{cx:x,cy:y,r:9,fill:"none",stroke:f,"stroke-width":1.6,opacity:.9}));
  s.appendChild(el("circle",{cx:x,cy:y,r:isN||isW?4.5:3.4,fill:f,opacity:past?.45:1}))});
 box.innerHTML="";box.appendChild(s)};
window.addEventListener("resize",function(){var a=window.__skyA;if(a)window.__sky(a[0],a[1],a[2],a[3])});
})();
"""


def sky():
    return '<div class="sky" id="sky" aria-hidden="true"></div>'


def dial(az, lang="en"):
    """Still Qibla dial: north at the top, a gold needle at the bearing."""
    a = math.radians(az); cx = cy = 43; r = 34
    x, y = cx + r * 0.86 * math.sin(a), cy - r * 0.86 * math.cos(a)
    ticks = "".join(
        f'<line x1="{cx + (r - (5 if i % 9 == 0 else 2.5)) * math.sin(math.radians(i * 10)):.1f}" y1="{cy - (r - (5 if i % 9 == 0 else 2.5)) * math.cos(math.radians(i * 10)):.1f}" x2="{cx + r * math.sin(math.radians(i * 10)):.1f}" y2="{cy - r * math.cos(math.radians(i * 10)):.1f}" stroke="rgba(255,255,255,{.55 if i % 9 == 0 else .22})" stroke-width="1.2"/>'
        for i in range(36))
    return (f'<svg class="dial" viewBox="0 0 86 86" aria-hidden="true"><circle cx="{cx}" cy="{cy}" r="{r + 4}" fill="rgba(255,255,255,.04)" stroke="rgba(255,255,255,.12)"/>{ticks}'
            f'<text x="{cx}" y="{cy - r + 15}" text-anchor="middle" font-size="9" font-family="Outfit,sans-serif" fill="rgba(255,255,255,.6)">{"ش" if lang == "ar" else "N"}</text>'
            f'<line x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}" stroke="#F6C35B" stroke-width="2.4" stroke-linecap="round"/>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.6" fill="#F6C35B"/><circle cx="{cx}" cy="{cy}" r="3" fill="#F1F5F4"/></svg>')


def dusk(seed=7):
    """The moment of iftar: glow low in the west (right in both languages); a young waxing crescent low in the west
    just above the glow, its lit edge towards the set sun (down and right), horns up and to the left; few stars yet,
    mostly in the east (left). Never mirrored. Nothing six-pointed."""
    st = []
    for i in range(18):
        x = (i * 67.3 + seed * 11) % 250; y = (i * 37.9) % 110 + 10
        st.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{.8 if i % 5 else 1.3}" fill="#fff" opacity="{.22 + (i % 4) / 10:.2f}"/>')
    return f'''<svg viewBox="0 0 400 230" preserveAspectRatio="xMidYMax slice" aria-hidden="true"><defs>
<linearGradient id="dk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0B1630"/><stop offset=".5" stop-color="#1B2C55"/><stop offset=".82" stop-color="#4d4766"/><stop offset="1" stop-color="#8a5a5c"/></linearGradient>
<radialGradient id="gl" cx=".92" cy="1" r=".85"><stop offset="0" stop-color="#F6B25B" stop-opacity=".8"/><stop offset=".35" stop-color="#E38F6B" stop-opacity=".3"/><stop offset="1" stop-color="#E38F6B" stop-opacity="0"/></radialGradient>
<radialGradient id="mg"><stop offset="0" stop-color="#FFF1C9" stop-opacity=".35"/><stop offset="1" stop-color="#FFF1C9" stop-opacity="0"/></radialGradient>
<mask id="cm{seed}"><rect x="-50" y="-50" width="100" height="100" fill="#fff"/><circle cx="-6" cy="0" r="12.5" fill="#000"/></mask></defs>
<rect width="400" height="230" fill="url(#dk)"/><rect width="400" height="230" fill="url(#gl)"/>{"".join(st)}
<g transform="translate(300 138) rotate(40)"><circle r="30" fill="url(#mg)"/><circle r="12" fill="#FFE9B0" mask="url(#cm{seed})"/></g>
<path d="M0 196 Q100 182 200 194 T400 188 V230 H0Z" fill="#0f1c25"/><path d="M0 212 Q140 202 260 213 T400 206 V230 H0Z" fill="#0a141b"/></svg>'''
