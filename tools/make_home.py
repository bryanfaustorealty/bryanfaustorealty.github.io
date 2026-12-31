#!/usr/bin/env python3
"""Build the main page (index.html) from the Hampton page's shared styles.
Usage: python3 make_home.py SITE_DIR   (reads SITE_DIR/hampton-orchards.html, writes SITE_DIR/index.html)
Project cards load live from each project's data files; tools/seo.py fills the
SEO head and the plain-HTML project list between its markers."""
import re, sys, os
SITE = sys.argv[1] if len(sys.argv) > 1 else '.'
src = open(os.path.join(SITE, 'hampton-orchards.html'), encoding='utf-8').read()

def block_before(marker):
    i = src.index(marker); j = src.rindex('<style>', 0, i); k = src.index('</style>', j) + 8
    return src[j:k]

base = src[src.index('<link rel="preconnect"'):src.index('</head>')]
base = re.sub(r'\.seo-list\{[^\n]*\n', '', base)
header_css = block_before('<header>')
hero_css = block_before('<section class="hero"')
contact_css = block_before('<section id="contact"')

GA_TAG = open(os.path.join(SITE,'hampton-orchards.html'),encoding='utf-8').read().split('<!--ga-->')[1].split('<!--/ga-->')[0]
GA_TAG = '<!--ga-->'+GA_TAG+'<!--/ga-->'

page = f'''<!DOCTYPE html>
<html lang="en-PH">
<head>
{GA_TAG}
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<!--seo:head--><title>Filinvest Properties in Pampanga and Makati</title><!--/seo:head-->
{base}</head>
<body>

{header_css}
<header><div class="wrap">
  <a class="brand" href="./" style="text-decoration:none"><b id="agentName">Bryan Eduard</b><span id="agentTitle">Sales Consultant · MFR Realty Corp.</span></a>
  <nav><a class="navx" href="#projects">Projects</a><a class="navx" href="#how">How it works</a><a class="navx" href="about.html">About</a><a class="cta" href="#contact">Inquire</a></nav>
</div></header>

{hero_css}
<style>.hero .chips{{display:flex;flex-wrap:wrap;gap:8px;margin-top:4px}}.hero .chips span{{font-size:13px;font-weight:600;padding:5px 12px;border-radius:999px;background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.25)}}</style>
<section class="hero" aria-label="Drone view of Filinvest projects">
  <picture><source media="(max-width:700px)" srcset="media/home-hero.jpg"><img src="media/home-hero-wide.jpg" alt="Drone views of Hampton Orchards, Claremont Phase 4 and 5, and 100 West Makati"></picture>
  <video id="heroVid" class="motion" muted loop playsinline autoplay preload="metadata" aria-hidden="true" poster="media/home-hero-wide.jpg"></video>
  <div class="cap"><div class="wrap">
    <span class="pill" id="heroPill" aria-hidden="true">Filinvest · Updated daily</span>
    <h1>Lots, homes and condos by Filinvest</h1>
    <p>Pampanga and Makati · Available units, prices and exclusive promos in one place</p>
    <div class="chips" id="heroChips"></div>
  </div></div>
</section>

<style>
#projects .wrap{{padding-block:48px}}
.sh{{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:end;gap:12px 24px;margin-bottom:20px}}
.sh h2{{font-size:34px;color:var(--navy)}}.sh p{{margin:6px 0 0;color:var(--mute)}}
.fchips{{display:flex;flex-wrap:wrap;gap:8px}}
.fchips button{{min-height:40px;padding:0 14px;border-radius:999px;border:1px solid var(--line);background:var(--card);color:var(--ink);font-weight:600;font-size:14px;cursor:pointer}}
.fchips button[aria-pressed=true]{{background:var(--navy);border-color:var(--navy);color:var(--card)}}
.pgrid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}}
.pc{{display:grid;grid-template-columns:minmax(0,200px) minmax(0,1fr);background:var(--card);border:1px solid var(--line);border-radius:16px;overflow:hidden;text-decoration:none;color:inherit;transition:box-shadow .2s,transform .2s}}
.pc:hover{{box-shadow:0 8px 24px rgba(15,23,42,.12);transform:translateY(-2px)}}
.pc .im{{position:relative;min-height:260px;background:#1E293B}}.pc .im img{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}
.pc .ty{{position:absolute;left:10px;top:10px;background:var(--teal);color:#fff;font-size:12px;font-weight:700;padding:4px 10px;border-radius:999px}}
.pc .bd{{padding:18px 20px;display:flex;flex-direction:column;gap:6px}}
.pc h3{{margin:0;font-size:22px;line-height:1.15;color:var(--navy)}}
.pc .loc{{font-size:14px;color:var(--mute)}}
.pc .kv{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:6px 0}}
.pc .kv small{{display:block;font-size:12px;color:var(--mute)}}.pc .kv strong{{font-size:17px;color:var(--ink)}}
.pc .xb{{align-self:flex-start;font-size:12px;font-weight:700;color:#B45309;background:light-dark(#FFFBEB,#2A2110);border:1px solid light-dark(#FCD34D,#7C5A12);border-radius:999px;padding:3px 10px}}
.pc .go{{margin-top:auto;padding-top:8px;font-weight:700;color:var(--teal)}}
.pc[hidden]{{display:none}}
.seo-list{{color:var(--mute);font-size:14px;grid-column:1/-1}}
.btn{{min-height:44px;display:flex;align-items:center;justify-content:center;gap:8px;border-radius:8px;font-weight:600;font-size:14px;text-decoration:none;cursor:pointer;border:1px solid var(--teal);color:var(--teal);background:transparent}}.btn.solid{{background:var(--teal);color:#fff}}
@media(max-width:900px){{.pgrid{{grid-template-columns:minmax(0,1fr)}}}}
@media(max-width:520px){{.pc{{grid-template-columns:minmax(0,1fr)}}.pc .im{{min-height:0;aspect-ratio:16/10}}.sh h2{{font-size:28px}}}}
#how{{background:var(--card);border-block:1px solid var(--line)}}#how .wrap{{padding-block:44px}}
.steps{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px;margin-top:20px;counter-reset:s}}
.steps li{{list-style:none;padding:18px;border:1px solid var(--line);border-radius:14px;background:var(--bg)}}
.steps li::before{{counter-increment:s;content:counter(s);display:inline-flex;align-items:center;justify-content:center;width:32px;height:32px;border-radius:50%;background:var(--teal);color:#fff;font-weight:700;margin-bottom:10px}}
.steps b{{display:block;font-size:17px;margin-bottom:4px}}.steps span{{color:var(--mute);font-size:15px}}
@media(max-width:800px){{.steps{{grid-template-columns:minmax(0,1fr)}}}}
</style>
<section id="projects" aria-labelledby="pH"><div class="wrap">
  <div class="sh"><div><h2 id="pH">Projects</h2><p>Tap a project to see every available unit, its price, location and drone footage.</p></div>
    <div class="fchips" id="fchips" role="group" aria-label="Filter projects"></div></div>
  <div class="pgrid" id="pgrid"><!--seo:list--><p style="color:var(--mute)">Loading projects…</p><!--/seo:list--></div>
</div></section>

<section id="how" aria-labelledby="hH"><div class="wrap">
  <h2 id="hH" style="font-size:30px;color:var(--navy)">How it works</h2>
  <ol class="steps" style="padding:0">
    <li><b>Pick a unit</b><span>Browse the projects and choose a lot, house or condo unit that fits your budget.</span></li>
    <li><b>Get your computation</b><span>Message me and I'll send the price breakdown for cash, deferred or bank financing, including current promos.</span></li>
    <li><b>Visit the site</b><span>Book a site visit and see the property in person before you reserve.</span></li>
  </ol>
</div></section>

{contact_css}
<section id="contact" aria-labelledby="cH"><div class="wrap">
  <div>
    <h2 id="cH">Not sure which project fits you?</h2>
    <p class="csub">Tell me your budget and how you plan to pay, and I'll suggest units to look at.</p>
    <a class="book" id="book" href="#contact">Book a site visit</a>
    <div class="panel" id="panel"></div>
  </div>
  <img loading="lazy" decoding="async" class="talk" src="media/talk-to-us.jpg" alt="Talk to us: Bryan Eduard, Sales Consultant">
  <p class="xlink" style="grid-column:1/-1;margin:0;font-size:15px;line-height:1.8"><span style="display:block"><b>Projects:</b> <a href="hampton-orchards.html" style="color:#fff;font-weight:600">Hampton Orchards Phase 2 →</a> · <a href="claremont-phase-4.html" style="color:#fff;font-weight:600">Claremont Phase 4 →</a> · <a href="claremont-phase-5.html" style="color:#fff;font-weight:600">Claremont Phase 5 →</a> · <a href="100west.html" style="color:#fff;font-weight:600">100 West Makati →</a></span><span style="display:block;margin-top:8px"><b>Buyer guides:</b> <a href="affordable-lots-pampanga.html" style="color:#fff;font-weight:600">Affordable lots in Pampanga →</a> · <a href="affordable-house-and-lot-pampanga.html" style="color:#fff;font-weight:600">Affordable house and lot in Pampanga →</a> · <a href="affordable-condo-makati.html" style="color:#fff;font-weight:600">Affordable condo in Makati →</a> · <a href="real-estate-investment-pampanga-makati.html" style="color:#fff;font-weight:600">Real estate investment →</a></span><span style="display:block;margin-top:8px"><a href="about.html" style="color:#fff;font-weight:600">About Bryan Eduard Fausto →</a></span></p>
  <p class="legal" id="legal"></p>
</div></section>
<div class="phonebar" id="phonebar"></div>

<script>
{{
const $=s=>document.querySelector(s);
const esc=v=>String(v).replace(/[&<>"']/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c]));
const mil=v=>'₱'+(v/1e6).toFixed(2).replace(/\\.?0+$/,'')+'M';
const P=[
 {{key:'lot',href:'hampton-orchards.html',name:'Hampton Orchards Phase 2',loc:'Bacolor, Pampanga',type:'Lot only',img:'media/hero_0085_s001.jpg',lots:'data/lots.json',site:'data/site.json',k:'lots',brand:'Aspire by Filinvest'}},
 {{key:'hl',href:'claremont-phase-4.html',name:'Claremont Phase 4',loc:'Mabalacat, Pampanga · near Clark',type:'House and lot',img:'media/claremont-ph4/houses_0440_s011.jpg',lots:'data/claremont-ph4/lots.json',site:'data/claremont-ph4/site.json',k:'lots',brand:'Futura by Filinvest'}},
 {{key:'lot',href:'claremont-phase-5.html',name:'Claremont Phase 5',loc:'Mabalacat, Pampanga · near Clark',type:'Lot only',img:'media/claremont-ph5/road_0437_t11.jpg',lots:'data/claremont-ph5/lots.json',site:'data/claremont-ph5/site.json',k:'lots',brand:'Futura by Filinvest'}},
 {{key:'condo',href:'100west.html',name:'100 West Makati',loc:'Gil Puyat Ave, Makati City',type:'Condo',img:'media/100west/tower_0503_s003.jpg',lots:'data/100west/units.json',site:'data/100west/site.json',k:'units',brand:'Aspire by Filinvest'}}];
const F=[['','All'],['lot','Lots'],['hl','House and lot'],['condo','Condos']];let flt='';
const hv=$('#heroVid'),mq=matchMedia('(max-width:700px)'),still=matchMedia('(prefers-reduced-motion:reduce)');
const setHero=()=>{{if(still.matches)return;const s=mq.matches?'media/home-hero.mp4':'media/home-hero-wide.mp4';if(hv.getAttribute('src')!==s){{hv.src=s;hv.poster=mq.matches?'media/home-hero.jpg':'media/home-hero-wide.jpg';hv.play().catch(()=>{{}})}}}};
const HS=[[3.2,'Hampton Orchards · Bacolor'],[6.1,'Claremont Phase 4 · Mabalacat'],[9.0,'Claremont Phase 5 · Mabalacat'],[99,'100 West · Makati']],hp=$('#heroPill');
hv.addEventListener('timeupdate',()=>{{const t=hv.currentTime,n='Now showing: '+HS.find(x=>t<x[0])[1];if(hp.textContent!==n)hp.textContent=n}});
setHero();mq.addEventListener('change',setHero);
const xOn=L=>!!(L.exclusive&&(!L.exclusive.until||Date.now()<=Date.parse(L.exclusive.until+'T23:59:59+08:00')));
Promise.all(P.map(p=>Promise.all([fetch(p.lots,{{cache:'no-cache'}}).then(r=>r.json()),fetch(p.site,{{cache:'no-cache'}}).then(r=>r.json())]))).then(rs=>{{
  rs.forEach(([L,S],i)=>{{const p=P[i],u=L[p.k];p.n=u.length;p.low=Math.min(...u.map(x=>x.tcp));
    const ar=u.map(x=>x.area);p.size=Math.min(...ar)===Math.max(...ar)?Math.min(...ar)+' sqm':Math.round(Math.min(...ar))+'–'+Math.round(Math.max(...ar))+' sqm';
    if(xOn(L)){{const c=u.filter(x=>x.xp&&x.xp.cash).map(x=>x.xp.cash),b=u.filter(x=>x.xp&&x.xp.btcp).map(x=>x.xp.btcp);
      p.promo=c.length?`Exclusive promo · cash from ${{mil(Math.min(...c))}}`:`Exclusive bank promo · from ${{mil(Math.min(...b))}}`;p.until=L.exclusive.untilText}}
    p.S=S}});
  draw();contact(rs[0][1]);
  $('#heroChips').innerHTML=`<span>${{P.reduce((a,p)=>a+p.n,0)}} units available</span><span>4 projects</span>`+(P.some(p=>p.promo)?`<span>Exclusive promos${{P.find(p=>p.promo).until?` until ${{esc(P.find(p=>p.promo).until)}}`:' available'}}</span>`:'');
}}).catch(()=>{{}});
function draw(){{
  $('#fchips').innerHTML=F.map(([k,t])=>`<button data-f="${{k}}" aria-pressed="${{k===flt}}">${{t}}</button>`).join('');
  $('#pgrid').innerHTML=P.map(p=>`<a class="pc" href="${{p.href}}"${{flt&&p.key!==flt?' hidden':''}}><div class="im"><img loading="lazy" decoding="async" src="${{p.img}}" alt="Drone view of ${{esc(p.name)}}"><span class="ty">${{p.type}}</span></div><div class="bd"><h3>${{esc(p.name)}}</h3><div class="loc">${{esc(p.loc)}} · ${{p.brand}}</div><div class="kv"><div><small>Available</small><strong>${{p.n}} units</strong></div><div><small>Total contract price</small><strong>from ${{mil(p.low)}}</strong></div><div><small>Size</small><strong>${{p.size}}</strong></div></div>${{p.promo?`<span class="xb">${{esc(p.promo)}}</span>`:''}}<span class="go">View available units →</span></div></a>`).join('');
}}
$('#fchips').addEventListener('click',e=>{{const b=e.target.closest('[data-f]');if(b){{flt=b.dataset.f;draw()}}}});
function contact(S){{
  const a=S.agent,w=S.websiteInfo,vib=(w.viber||a.phoneE164).replace(/[^+\\d]/g,'');
  const L=t=>{{const o={{viber:'viber://chat?number='+encodeURIComponent(vib),call:'tel:'+a.phoneE164,mail:'mailto:'+a.email+'?subject='+encodeURIComponent('Property inquiry')+'&body='+encodeURIComponent(t)}};if(w.messengerPage)o.fb='https://m.me/'+encodeURIComponent(w.messengerPage.replace(/^@/,'').trim())+'?text='+encodeURIComponent(t);return o}};
  const f=a.name.split(' ')[0],k=L(`Hi ${{f}}! I'd like to ask about your Filinvest projects.`),kv=L(`Hi ${{f}}! I'd like to book a site visit.`);
  const IC={{fb:"M12 3C6.5 3 3 6.8 3 11.2c0 2.4 1.1 4.5 3 5.9V21l3.3-1.8c.9.2 1.8.4 2.7.4 5.5 0 9-3.8 9-8.2S17.5 3 12 3zM7 13l3.5-3.5 2.5 2.5L17 9l-3.5 3.5L11 10z",viber:"M5 4h14v11H9l-4 4zM9 8h6M9 11h4",call:"M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2",mail:"M3 6h18v12H3zM3 7l9 6 9-6"}};
  const svg=d=>`<svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="${{d}}"></path></svg>`;
  const ext=u=>/^https?:/.test(u)?' target="_blank" rel="noopener"':'';
  const bk=$('#book');bk.href=kv.fb||kv.viber;if(kv.fb){{bk.target='_blank';bk.rel='noopener'}}
  const rows=[k.fb&&['fb','Messenger','Message me on Facebook',k.fb],['viber','Viber',a.phone,k.viber],['call','Call',a.phone,k.call],['mail','Email',a.email,k.mail]].filter(Boolean);
  $('#panel').innerHTML=`<div class="who"><img loading="lazy" decoding="async" src="media/avatar.jpg" alt=""><div><b>${{esc(a.name)}}</b><span>${{esc(a.title)}} · ${{esc(w.brokerName||'')}}</span></div></div>`+rows.map(([i,l,v,u])=>`<a class="row" href="${{esc(u)}}"${{ext(u)}}><i>${{svg(IC[i])}}</i><div><small>${{esc(l)}}</small><strong>${{esc(v)}}</strong></div><svg class="chev" aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 6l6 6-6 6"></path></svg></a>`).join('');
  new IntersectionObserver(es=>es.forEach(en=>$('#phonebar').classList.toggle('hide',en.isIntersecting)),{{threshold:.15}}).observe($('#contact'));
  $('#phonebar').innerHTML=`<a class="btn" style="border-color:#1E3A5F;color:var(--navy)" href="${{esc(k.fb||k.viber)}}"${{k.fb?' target="_blank" rel="noopener"':''}}>Message us</a><a class="btn solid" href="${{esc(kv.fb||kv.viber)}}"${{kv.fb?' target="_blank" rel="noopener"':''}}>Book a site visit</a>`;
  $('#legal').innerHTML=`Supervising broker: ${{esc(w.brokerName||'')}}, PRC License No. ${{esc(w.brokerPrcNo||'')}}. Prices are from official Filinvest price lists; each project's permit, owner and completion details are on its page.${{P.some(p=>p.promo)?` Exclusive promo prices are a sample computation, ${{P.find(p=>p.promo).until?`valid until ${{esc(P.find(p=>p.promo).until)}}, `:''}}subject to change without prior notice.`:''}} Bank amortization is an estimate; the bank's prevailing rate on approval applies. All payments are made to Filinvest Land, Inc's official payment channel.`;
}}
}}
</script>
</body>
</html>
'''
open(os.path.join(SITE, 'index.html'), 'w', encoding='utf-8').write(page)
print('index.html written', len(page))
