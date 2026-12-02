#!/usr/bin/env python3
"""Builds android-test.html and ar/android-test.html (testers page v2) from the v1 pages at commit a3121e8.
Keeps each page's head, fonts, sprite, step illustrations, nav and footer; replaces the styles and the body."""
import re, subprocess, sys
import os
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def orig(path):
    return subprocess.run(['git', '-C', REPO, 'show', 'a3121e8:' + path], capture_output=True, text=True, check=True).stdout

C = {
 'en': dict(
  title_h1='Try Arihna on Android <span class="nw">before everyone</span>',
  sub='Version 1.3, for friends and family. Join in three steps with your Google account, and help shape the release.',
  cta1='Join in three steps', cta2='Watch the tour', cta2s='47 s',
  skynote='This sky follows the clock on your phone.',
  trust=[('shield-check','Nothing collected'),('calendar-check','Keep it 14 days')],
  groups=[('rosette-discount-check','Official timetables',[0,1,2]),('file-text','Published timetables',[3,4,5,6]),('building-mosque','The method local mosques use',[7,8,9])],
  steps_h='Join in three steps', steps_p='Use the same Google account each time.',
  steps=[('Join the testers group','Sign in to Google Groups with the Google account you use on your phone.','Join the group'),
         ('Become a tester','Accept the invitation on Google Play, with the same Google account.','Accept on Google Play'),
         ('Install Arihna','Install it from Google Play. Updates then arrive like any other app.','Open Google Play')],
  wait_note='Do the steps in order: Google Play shows Arihna only after step 2. If it says Item not found, shows an error or says the app isn\'t available, check that the Play Store uses the same Google account, wait a few minutes and open the link again.',
  tour_h='See it before you start', tour_p='A 47-second tour of the first steps. No sound.', play='Play the tour',
  chapters=[(3.4,'Join the group'),(7.9,'Become a tester'),(12.4,'Install'),(16.9,'Use My location'),(22.0,'Allow notifications and alarms'),(29.0,'Add a widget'),(34.4,'Keep it 14 days'),(38.2,'Send feedback')],
  chap_label='Jump to a part of the tour',
  vid_label='A short illustrated tour of the first steps: joining, installing, allowing alerts, adding a widget and sending feedback',
  days_h='Your 14 days', days_p='Google asks that testers keep the app for at least 14 days. Here is what helps us most.',
  days=[('Day 1','Set it up','Choose your place, allow the alerts and add a widget.'),
        ('Days 2 to 7','Compare','Check the times against your mosque, and try the Qibla.'),
        ('Days 8 to 14','Make it part of your day','Use it as you normally would, and tell us what you notice.'),
        ('Each prayer','Listen','Tell us if an adhan comes late, early or not at all.')],
  dayw='day', dayws='days',
  safe_h='Nothing is collected here',
  safe=['Google handles joining and installing.','Only the Arihna team, who manage the Google group, can see your email.','You can leave at any time from the same Google Play link.','The app itself collects no personal data. <a href="privacy.html">Read the privacy policy</a>'],
  where_h='In ten countries', where_p='Times follow each country\'s published timetable, or the method its mosques use.',
  countries=['United Arab Emirates','Saudi Arabia','Egypt','Jordan','Qatar','Oman','Bahrain','United Kingdom','United States','Canada'],
  fb_h='Feedback', fb='Send it from the app menu, under Support, or write to <a class="mail" href="mailto:arihna.app@gmail.com">arihna.app@gmail.com</a>.',
  end_h='Ready when you are', end_p='Start with step 1, on your Android phone.', end_btn='Join the testers group',
  thanks='Thank you for trying Arihna early.',
  sec='s', min_label='min',
 ),
 'ar': dict(
  title_h1='جرّب أرحنا على أندرويد <span class="nw">قبل الجميع</span>',
  sub='الإصدار 1.3، للأهل والأصدقاء. انضم في ثلاث خطوات بحساب <bdi>Google</bdi>، وساعدنا في تجهيز الإصدار.',
  cta1='انضم في ثلاث خطوات', cta2='شاهد فيديو قصيرًا', cta2s='47 ثانية',
  skynote='تتبدّل هذه السماء مع الساعة في هاتفك.',
  trust=[('shield-check','لا نجمع شيئًا'),('calendar-check','أبقِه 14 يومًا')],
  groups=[('rosette-discount-check','الجداول الرسمية',[0,1,2]),('file-text','الجداول المنشورة',[3,4,5,6]),('building-mosque','الطريقة التي تتبعها المساجد',[7,8,9])],
  steps_h='انضم في ثلاث خطوات', steps_p='استخدم حساب <bdi>Google</bdi> نفسه في كل مرة.',
  steps=[('انضم إلى مجموعة المختبرين','سجّل الدخول إلى مجموعات <bdi>Google</bdi> بحساب <bdi>Google</bdi> الذي تستخدمه على هاتفك.','انضم إلى المجموعة'),
         ('كن مختبِرًا','اقبل الدعوة على <bdi>Google Play</bdi>، بحساب <bdi>Google</bdi> نفسه.','اقبل الدعوة على <bdi>Google Play</bdi>'),
         ('ثبّت أرحنا','ثبّته من <bdi>Google Play</bdi>، وستصلك التحديثات بعدها كأي تطبيق آخر.','افتح <bdi>Google Play</bdi>')],
  wait_note='اتبع الخطوات بالترتيب: لا يظهر أرحنا في <bdi>Google Play</bdi> إلا بعد الخطوة 2. وإن ظهرت رسالة <bdi>Item not found</bdi> أو رسالة خطأ أو أن التطبيق غير متاح، فتأكد أن متجر <bdi>Play</bdi> يستخدم حساب <bdi>Google</bdi> نفسه، ثم انتظر بضع دقائق وافتح الرابط مرة أخرى.',
  tour_h='شاهده قبل أن تبدأ', tour_p='فيديو قصير للخطوات الأولى، مدته 47 ثانية وبلا صوت.', play='شغّل الفيديو',
  chapters=[(3.4,'انضم إلى المجموعة'),(7.9,'كن مختبِرًا'),(12.4,'ثبّت التطبيق'),(16.9,'اختر موقعي'),(22.0,'اسمح بالإشعارات والمنبّهات'),(29.0,'أضف أداة'),(34.4,'أبقِه 14 يومًا'),(38.2,'أرسل ملاحظاتك')],
  chap_label='انتقل إلى جزء من الفيديو',
  vid_label='فيديو قصير مصوّر للخطوات الأولى: الانضمام والتثبيت والسماح بالتنبيهات وإضافة أداة وإرسال الملاحظات',
  days_h='أيامك الأربعة عشر', days_p='تطلب Google من المختبرين إبقاء التطبيق 14 يومًا على الأقل. هذا ما يفيدنا أكثر.',
  days=[('اليوم الأول','جهّزه','اختر مكانك، واسمح بالتنبيهات، وأضف أداة.'),
        ('من اليوم 2 إلى 7','قارن','قارن المواقيت بمسجدك، وجرّب القبلة.'),
        ('من اليوم 8 إلى 14','اجعله جزءًا من يومك','استخدمه كعادتك، وأخبرنا بما تلاحظه.'),
        ('مع كل صلاة','استمع','أخبرنا إن تأخر الأذان أو تقدّم أو لم يصل.')],
  dayw='يوم', dayws='أيام',
  safe_h='لا نجمع شيئًا هنا',
  safe=['تتولى <bdi>Google</bdi> الانضمام والتثبيت.','لا يرى بريدك الإلكتروني إلا فريق أرحنا الذي يدير المجموعة.','يمكنك مغادرة التجربة في أي وقت من رابط <bdi>Google Play</bdi> نفسه.','التطبيق نفسه لا يجمع أي بيانات شخصية. <a href="../privacy.html?lang=ar">اقرأ سياسة الخصوصية</a>'],
  where_h='في عشر دول', where_p='تتبع المواقيت الجدول المنشور في كل دولة، أو الطريقة التي تتبعها مساجدها.',
  countries=['الإمارات','السعودية','مصر','الأردن','قطر','عُمان','البحرين','المملكة المتحدة','الولايات المتحدة','كندا'],
  fb_h='ملاحظاتك', fb='أرسلها من قائمة التطبيق، ضمن «الدعم»، أو راسلنا على <a class="mail" href="mailto:arihna.app@gmail.com"><bdi>arihna.app@gmail.com</bdi></a>.',
  end_h='جاهز متى شئت', end_p='ابدأ بالخطوة الأولى من هاتفك الأندرويد.', end_btn='انضم إلى مجموعة المختبرين',
  thanks='شكرًا لمشاركتك في تجربة أرحنا.',
  sec='ث', min_label='د',
 )}
LINKS = dict(GROUP_URL='https://groups.google.com/g/arihna-testers',
             OPTIN_URL='https://play.google.com/apps/testing/com.amrhafez.arihna',
             PLAY_URL='https://play.google.com/store/apps/details?id=com.amrhafez.arihna')
LINK_ORDER = ['GROUP_URL', 'OPTIN_URL', 'PLAY_URL']

ARROW = '<svg class="arw" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
DOWN = '<svg class="arw" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 5v14M6 13l6 6 6-6"/></svg>'
PLAYI = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l11-6.5z" fill="currentColor"/></svg>'
CHECK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.2 4.2L19 7"/></svg>'
SHIELD = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l7 3v5.5c0 4.3-2.9 8.1-7 9.5-4.1-1.4-7-5.2-7-9.5V6z"/><path d="M9 12l2.2 2.2L15.5 10"/></svg>'
GLOBE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c2.4 2.4 3.6 5.2 3.6 8.5s-1.2 6.1-3.6 8.5c-2.4-2.4-3.6-5.2-3.6-8.5S9.6 5.9 12 3.5z"/></svg>'
BUBBLE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 5.5h16v10.5H9.5L5 19.5V16H4z"/><path d="M8.5 9.5h7M8.5 12.5h4.5"/></svg>'

import os as _os
_IC = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'icons')
def ti(name, cls='ti'):
    """Tabler icon (MIT, icons/LICENSE-tabler.txt), inlined, stroke 1.6, decorative."""
    s = open(_os.path.join(_IC, name + '.svg')).read()
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    s = re.sub(r'\s+', ' ', s).strip()
    s = re.sub(r'<svg[^>]*>', f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">', s, count=1)
    if name in FLIP:
        s = s.replace(f'<svg class="{cls}"', f'<svg class="{cls} flip"', 1)
    return s.replace('<path stroke="none" d="M0 0h24v24H0z" fill="none"/>', '').replace(' />', '/>').replace('> <', '><')
CHAP_IC = ['users', 'user-check', 'download', 'map-pin', 'bell', 'layout-grid', 'calendar-check', 'message-circle']
DAY_IC = ['adjustments', 'building-mosque', 'calendar-stats', 'bell-ringing']
SAFE_IC = ['login', 'eye-off', 'logout', 'database-off']
FLIP = {'login', 'logout', 'message-circle'}
CSS = open(__file__.replace('build.py', 'page.css')).read()
JS = open(__file__.replace('build.py', 'page.js')).read()

def build(lang):
    path = 'android-test.html' if lang == 'en' else 'ar/android-test.html'
    pre = '' if lang == 'en' else '../'
    src = orig(path)
    t = C[lang]
    head_top = src[:src.index('<style>')]
    head_top = head_top.replace('<meta name="theme-color" content="#081428">', '<meta name="theme-color" content="#0A1117">')
    faces = ''.join(re.findall(r'@font-face\{[^}]*\}', src[src.index('<style>'):src.index('</style>')]))
    sprite = re.search(r'<svg class="sprite".*?</svg>', src, re.S).group(0)
    nav = re.search(r'<nav class="nav">.*?</nav>', src, re.S).group(0)
    foot = re.search(r'<footer class="foot">.*?</footer>', src, re.S).group(0)
    vis = re.findall(r'<div class="vis">(<svg.*?</svg>)</div>', src, re.S)
    assert len(vis) == 3, len(vis)
    hero_ph = re.search(r'<svg class="hph".*?</svg>', src, re.S).group(0)
    # hero phone: keep the drawing, its screen sky is replaced by the live sky gradient (id hs2)
    hero_ph = hero_ph.replace('class="hph"', 'class="hph" id="hph"').replace('fill="url(#hs)"', 'fill="url(#hs2)"', 1)
    hero_ph = hero_ph.replace('</svg>', '<defs><linearGradient id="hs2" x1="0" y1="0" x2="0" y2="1"><stop id="g0" offset="0" stop-color="#081428"/><stop id="g1" offset=".45" stop-color="#0F2A4F"/><stop id="g2" offset=".75" stop-color="#24578A"/><stop id="g3" offset=".92" stop-color="#E7B583"/></linearGradient></defs></svg>')
    dirr = 'rtl' if lang == 'ar' else 'ltr'

    steps = ''
    for i, ((h, p, b), v) in enumerate(zip(t['steps'], vis)):
        key = LINK_ORDER[i]
        if i == 0:  # neutral glyph instead of the third (blue) accent
            v = v.replace('#9CC4EE', '#F1F5F4').replace('rgba(124,170,224,.16)', 'rgba(255,255,255,.08)')
        note = f'<p class="wn">{t["wait_note"]}</p>' if i == 2 else ''
        steps += (f'<li class="st rv" style="--d:{i*90}ms"><div class="vis">{v}</div><div class="cap"><span class="num">{i+1}</span><div><h3>{h}</h3><p>{p}</p>{note}</div></div>'
                  f'<div class="go"><a class="btn" data-link="{key}" href="{LINKS[key]}" rel="noopener">{b}{ARROW}</a></div></li>')
    chap = ''.join(f'<li><button type="button" data-t="{s}"><span class="ci">{ti(CHAP_IC[k])}</span><span class="cn">{n}</span><span class="tc">0:{int(s):02d}</span></button></li>' for k, (s, n) in enumerate(t['chapters']))
    days = ''
    for i, (d, h, p) in enumerate(t['days']):
        days += f'<li class="dy rv" style="--d:{i*90}ms"><span class="di">{ti(DAY_IC[i])}</span><span class="dl">{d}</span><h3>{h}</h3><p>{p}</p></li>'
    dots = ''.join(f'<i style="--i:{i}"></i>' for i in range(14))
    safe = ''.join(f'<li><span class="si">{ti(SAFE_IC[k])}</span><span>{s}</span></li>' for k, s in enumerate(t['safe']))
    ctry = ''.join(f'<div class="cg"><div class="cgh"><span class="gi">{ti(ic)}</span><b>{lab}</b></div><ul class="ctry">' + ''.join(f'<li>{t["countries"][k]}</li>' for k in idx) + '</ul></div>' for ic, lab, idx in t['groups'])
    trust = ''.join(f'<li>{ti(ic)}<span>{lab}</span></li>' for ic, lab in t['trust'])

    body = f'''<body>
{sprite}
<div class="site" lang="{lang}" dir="{dirr}">
<header class="hero" id="top"><div class="sky" id="sky" aria-hidden="true"><div class="stars" id="stars"></div><div class="sun" id="sun"></div><svg class="moon" id="moon" viewBox="-22 -22 44 44"><circle r="20" fill="rgba(241,245,244,.12)"/><path id="moonlit" fill="#F1F5F4" d=""/></svg><div class="land"><svg viewBox="0 0 1440 220" preserveAspectRatio="none"><path d="M0 220V96Q360 70 720 100T1440 84V220Z" fill="#16262D"/><path d="M0 220V150Q420 134 860 160T1440 146V220Z" fill="#0F1A20"/><path d="M0 220V196Q480 186 960 204T1440 194V220Z" fill="#0A1117"/></svg></div></div>
<div class="wrap">{nav}
<div class="hgrid"><div class="htxt"><h1 class="rv in">{t["title_h1"]}</h1><p class="sub rv in" style="--d:120ms">{t["sub"]}</p>
<div class="ctas rv in" style="--d:220ms"><a class="btn" href="#steps">{t["cta1"]}{DOWN}</a><a class="btn ghost" href="#tour"><span class="pi">{PLAYI}</span>{t["cta2"]}<span class="dur">{t["cta2s"]}</span></a></div>
<ul class="trust rv in" style="--d:300ms">{trust}</ul>
</div>
<div class="hv rv in" style="--d:160ms" aria-hidden="true"><span class="ring r1"></span><span class="ring r2"></span>{hero_ph}</div></div></div><div class="hfoot"><div class="wrap"><p class="skynote">{t["skynote"]}</p></div></div></header>
<main>
<section class="steps wrap" id="steps"><div class="shd rv"><h2>{t["steps_h"]}</h2><p>{t["steps_p"]}</p></div>
<ol class="steps3"><span class="rail" aria-hidden="true"><span class="fill"></span></span>{steps}</ol></section>
<section class="tour" id="tour"><div class="wrap tgrid"><div class="ttxt rv"><h2>{t["tour_h"]}</h2><p>{t["tour_p"]}</p>
</div><ol class="chap rv" style="--d:80ms" aria-label="{t["chap_label"]}">{chap}</ol>
<div class="stage rv" style="--d:120ms"><div class="vid"><video id="vid" preload="none" playsinline poster="{pre}film/android-tour-{lang}.webp" width="1080" height="1350" aria-label="{t["vid_label"]}"><source src="{pre}film/android-tour-{lang}.mp4" type="video/mp4"></video>
<button type="button" class="bigplay" id="bigplay"><span class="pc">{PLAYI}</span><span class="pl">{t["play"]}</span></button></div></div></div></section>
<section class="days wrap"><div class="shd rv"><h2>{t["days_h"]}</h2><p>{t["days_p"]}</p></div>
<div class="track rv" aria-hidden="true"><div class="dots" id="dots">{dots}</div></div>
<ol class="dgrid">{days}</ol></section>
<section class="know wrap"><div class="kc safe rv"><span class="ico nt">{ti("shield-check")}</span><h2>{t["safe_h"]}</h2><ul class="ck">{safe}</ul></div>
<div class="kc where rv" style="--d:90ms"><span class="ico nt">{ti("world")}</span><h2>{t["where_h"]}</h2><p class="kp">{t["where_p"]}</p><div class="cgs">{ctry}</div>
<div class="fb"><span class="ico nt sm">{ti("message-circle")}</span><p><b>{t["fb_h"]}</b>{t["fb"]}</p></div></div></section>
<section class="end"><div class="esky" aria-hidden="true"></div><div class="wrap ein rv"><svg class="elg" viewBox="0 0 1024 1024" aria-hidden="true"><use href="#mk"/></svg><h2>{t["end_h"]}</h2><p>{t["end_p"]}</p>
<a class="btn" data-link="GROUP_URL" href="{LINKS["GROUP_URL"]}" rel="noopener">{t["end_btn"]}{ARROW}</a><p class="thanks">{t["thanks"]}</p></div></section>
</main>
<div class="wrap">{foot}</div></div>
<script>{JS}</script>
</body>
</html>
'''
    out = head_top + '<style>' + faces + '\n' + CSS + '</style>\n</head>\n' + body
    # Comment at top mentions the v1 layout; keep the link notes, add a v2 line.
    out = out.replace('Links (filled 2 Dec 2026).', 'Layout v2 (2 Dec 2026): live sky hero, steps, tour with chapters, 14 days, good to know, final call.\n  Built by build.py from the v1 page. Links (filled 2 Dec 2026).', 1)
    out = out.replace('no third-party scripts or embeds.', 'no third-party scripts or embeds. One small inline script (sky, reveals, tour chapters).', 1)
    open(f'{REPO}/{path}', 'w').write(out)
    print(path, len(out))

for l in ('en', 'ar'):
    build(l)
