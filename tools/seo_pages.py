#!/usr/bin/env python3
"""Ramadan 2027 timetable pages and country hub pages (Amr approved 7 Dec 2026).

Built from the same data/cities-*.json as the city pages (the app's own engine), by tools/city_page.py.
Output, in English and Arabic:
  ramadan/<slug>/        suhoor ends (Fajr), iftar (Maghrib), Isha and the hours of fasting for every day of Ramadan
  ramadan/               every city's Ramadan page, by country
  prayer-times/<hub>/    a country: today's times in every city, its source, and links
No Imsak column: Arihna shows Fajr as the end of suhoor and adds no separate Imsak time.
"""
import html, json, os, re, datetime
import city_page as C
import site_art

AR_DIG = None
FLAG = {"ae": "ae", "sa": "sa", "eg": "eg", "gb": "gb", "us": "us", "ca": "ca"}
J = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))


def style(pre):
    css = re.search(r"<style>(.*?)</style>", C.page("ae", "dubai", "en"), re.S).group(1)
    return css.replace("../../fonts/", pre + "fonts/") + RCSS


RCSS = """
.lead{margin:12px 0 0;color:var(--fg2);font-size:15.5px;max-width:60ch}
.exp{margin:14px 0 0;padding:12px 14px;border-radius:16px;background:rgba(255,255,255,.06);font-size:14.5px;color:var(--fg2);max-width:62ch}
.exp b{color:var(--fg);font-weight:500}
table.rt,table.ht{min-width:0}
.rt th,.rt td,.ht th,.ht td{padding:10px 8px;white-space:nowrap}
@media (max-width:420px){.rt,.ht{font-size:13.5px}.rt th,.rt td,.ht th,.ht td{padding:10px 6px}.rt thead th,.ht thead th{white-space:normal;vertical-align:bottom}.ht tbody th{white-space:normal}}
.rt td.fh{color:var(--fg2)}
.rt tbody tr:first-child{background:none}.rt tbody tr:first-child th b{color:var(--fg)}
.rt tbody tr.now{background:rgba(246,195,91,.12)}.rt tbody tr.now th b{color:var(--sun)}
.rt thead th small{display:block;font-weight:400;font-size:11.5px}
.times.rt3{grid-template-columns:repeat(3,minmax(0,1fr))}.times.rt3 .n{min-height:2.6em;display:flex;align-items:flex-end;justify-content:center;line-height:1.3}
.note{margin:10px 2px 0;font-size:13.5px;color:var(--muted);max-width:65ch}
.grp{margin-top:26px}.grp h2{display:flex;align-items:center;gap:10px}.grp h2 img{width:24px;height:17px;border-radius:3px;box-shadow:0 0 0 1px rgba(255,255,255,.2)}
.ht tbody tr:first-child{background:none}.ht a{text-decoration:none}.ht a:hover{text-decoration:underline}
.ht td,.ht th{padding-inline:10px}
"""


def head(lang, title, desc, canon, alt_en, alt_ar, pre, ld):
    rtl = lang == "ar"
    return f'''<!doctype html>
<html lang="{lang}" dir="{'rtl' if rtl else 'ltr'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="theme-color" content="#081428">
<meta name="apple-itunes-app" content="app-id=6828256774">
<link rel="canonical" href="{canon}">
<link rel="alternate" hreflang="en" href="{alt_en}">
<link rel="alternate" hreflang="ar" href="{alt_ar}">
<link rel="alternate" hreflang="x-default" href="{alt_en}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Arihna · أرحنا"><meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{canon}"><meta property="og:image" content="https://getarihna.com/img/og-12-{lang}.jpg">
<link rel="icon" href="{pre}icons/icon-192.png"><link rel="apple-touch-icon" href="{pre}icons/apple-touch-icon.png">
<link rel="preload" href="{pre}fonts/{'NotoSansArabic' if rtl else 'Outfit'}-400.woff2" as="font" type="font/woff2" crossorigin>
<script type="application/ld+json">{J(ld)}</script>
<style>{style(pre)}</style>
</head>
<body>
<div class="w">
<header><div class="top"><a class="brand" href="{pre}{'ar/' if rtl else ''}"><img src="{pre}icons/icon-192.png" alt="" width="32" height="32"><span>{'أرحنا' if rtl else 'Arihna'}</span></a><a class="lang" href="{alt_en if rtl else alt_ar}" hreflang="{'en' if rtl else 'ar'}">{'English' if rtl else 'العربية'}</a></div></header>
<main>
'''


def foot(lang, pre, script=""):
    rtl = lang == "ar"
    q = "?lang=ar" if rtl else ""
    rights = "© 2026 عمرو حافظ. جميع الحقوق محفوظة" if rtl else "© 2026 Amr Hafez. All rights reserved"
    return f'''</main>
<footer><span>{rights}</span><span><a href="{pre}privacy.html{q}">{'الخصوصية' if rtl else 'Privacy'}</a>{'، ' if rtl else ' · '}<a href="{pre}support.html{q}">{'الدعم' if rtl else 'Support'}</a>{'، ' if rtl else ' · '}{'تُحدَّث شهريًا' if rtl else 'Updated monthly'}</span></footer>
</div>
{script}
</body>
</html>
'''


def app_box(lang, pre, ct, ram=True):
    rtl = lang == "ar"
    h = "السماء والعد التنازلي والتنبيهات، في التطبيق" if rtl else "The sky, the countdown and alerts, in the app"
    mid = ("مع عدٍّ تنازلي للإفطار وتذكير اختياري بالسحور" if ram else "مع بوصلة القبلة والقمر والتقويم الهجري") if rtl else ("with a countdown to iftar and an optional suhoor reminder" if ram else "with a Qibla compass, the moon and the Hijri calendar")
    p = (f"يرسم أرحنا المواقيت على مسار الشمس الحقيقي، {mid}. مجاني، وسيبقى مجانيًا. بلا إعلانات، ولا نجمع أي بيانات."
         if rtl else f"Arihna draws the times on the sun's real path, {mid}. Free, and it will stay free. No ads. No data collected.")
    dl = "حمّل من App Store" if rtl else "Download on the App Store"
    return f'<section class="app"><div><h2>{h}</h2><p>{p}</p></div><a href="{C.STORE}{ct}-{lang}"><img src="{pre}img/badge-app-store.svg" alt="{dl}" width="150" height="50"></a></section>'


def dur(m):
    return f"{m // 60}:{m % 60:02d}"


def ram_idx(D):
    return [i for i, h in enumerate(D["hijri"]["en"]) if "Ramadan 1448" in h]


def eid_day(D):
    for e in D["ev"]:
        if e["n"] == "Eid al-Fitr": return e["g"]


def ramadan_page(cc, slug, lang):
    D = C.DATA[cc]; M = C.META[cc]; K = C.CTRY[cc][lang]; rtl = lang == "ar"
    c = D["cities"][slug]; T = c["times"]; HAN = c.get("hanafi"); days = D["days"]; hij = D["hijri"][lang]
    city = D["names"][slug] if rtl else c["loc"]["name"]
    R = ram_idx(D); i0, i1 = R[0], R[-1]
    OFFI = D.get("official", {}).get(slug) or [1] * len(days)
    fast = [T[i][4] - T[i][0] for i in R]
    lo, hi = min(fast), max(fast)
    pre = "../../../" if rtl else "../../"
    self_href = f"https://getarihna.com/{'ar/' if rtl else ''}ramadan/{slug}/"
    en_u, ar_u = f"https://getarihna.com/ramadan/{slug}/", f"https://getarihna.com/ar/ramadan/{slug}/"
    g0 = C.glong(days[i0], lang); eid = eid_day(D); eid.setdefault("wd", (datetime.date(eid["y"], eid["m"], eid["d"]).isoweekday()) % 7)
    geid = C.glong(eid, lang)
    t = lambda m: " ".join(C.hm(m, lang))
    official = bool(OFFI[i0])
    def words(m):
        h, mi = divmod(m, 60)
        if not rtl: return f"{h} hours {mi} minutes" if mi else f"{h} hours"
        hw = "ساعة واحدة" if h == 1 else "ساعتان" if h == 2 else f"{h} ساعات" if 3 <= h <= 10 else f"{h} ساعة"
        mw = "" if not mi else "دقيقة واحدة" if mi == 1 else "دقيقتان" if mi == 2 else f"{mi} دقائق" if 3 <= mi <= 10 else f"{mi} دقيقة"
        return hw + (" و" + mw if mw else "")
    place, rest = M["en_r"].split(", ", 1)
    t_ar = M["ar_t"] if official else ("طريقة " + M["ar_t"] if not M["ar_t"].startswith("طريقة") else M["ar_t"])
    t_en = M["en_t"] if official or M["en_t"] == "ISNA" or cc in ("gb",) else M["en_t"] + " method"
    auth_ar = K["auth"] if official else K["calc"]
    auth_en = K["auth"] if official else K["calc"][0].lower() + K["calc"][1:]
    if rtl:
        title = f"إمساكية رمضان 2027 في {city}: السحور والإفطار، {t_ar} | أرحنا"
        desc = f"إمساكية رمضان 1448 (2027) في {city}: نهاية السحور (الفجر) والإفطار (المغرب) والعشاء وساعات الصيام لكل يوم، {('من ' + auth_ar) if official else auth_ar}. تطبيق أرحنا مجاني، بلا إعلانات ولا جمع بيانات."
        h1 = f"إمساكية رمضان 2027 في {city}"
        lead = f"نهاية السحور عند الفجر، والإفطار عند المغرب، لكل يوم من رمضان 1448."
        exp = f"يُتوقع أن يبدأ رمضان يوم <b>{g0}</b> {M['ar_r']}. يُعتمد أول الشهر عند إعلانه؛ وإن بدأ بعد يوم تتأخر التواريخ يومًا وتتغير المواقيت بنحو دقيقة. عيد الفطر متوقع يوم <b>{geid}</b>."
        tiles = [("ينتهي السحور<br>الفجر", T[i0][0]), ("الإفطار<br>المغرب", T[i0][4])]
        first = "اليوم الأول"; fl = "ساعات الصيام"; shortest = "أقصر صيام"; longest = "أطول صيام"
        hd = ["اليوم", ("ينتهي السحور", "الفجر"), ("الإفطار", "المغرب"), ("العشاء", ""), ("ساعات الصيام", "")]
        src = K["src"].format(c=city) if official else K["calc"]
        q = [(f"متى يبدأ رمضان 2027 في {city}؟", re.sub("<.*?>", "", exp.split(" عيد")[0])),
             (f"متى ينتهي السحور في {city}؟", f"عند أذان الفجر: {t(T[i0][0])} في اليوم الأول و{t(T[i1][0])} في اليوم الأخير. يعرض أرحنا الفجر نهايةً للسحور، ولا يضيف وقت إمساك منفصلًا."),
             (f"متى موعد الإفطار في {city}؟", f"عند أذان المغرب: {t(T[i0][4])} في اليوم الأول و{t(T[i1][4])} في اليوم الأخير.")]
        rnum = lambda n: f"{n} رمضان"
        back = f"مواقيت الصلاة اليوم في {city}"; allr = "إمساكية رمضان في مدن أخرى"
        umq = "لا يضيف أرحنا وقتًا للإمساك قبل الفجر." + (" في رمضان يجعل تقويم أم القرى العشاء بعد المغرب بساعتين." if cc == "sa" else "")
        ramday = "رمضان"
    else:
        title = f"Ramadan 2027 Timetable {city}: Suhoor and Iftar, {t_en} | Arihna"
        desc = f"Ramadan 1448 (2027) timetable for {city}: when suhoor ends (Fajr), iftar (Maghrib), Isha and the hours of fasting for every day, {('from ' + auth_en) if official else auth_en}. The Arihna app is free, with no ads and no data collected."
        h1 = f"Ramadan 2027 timetable for {city}"
        lead = "Suhoor ends at Fajr and iftar is at Maghrib, for every day of Ramadan 1448."
        exp = f"Ramadan is expected to begin {place} on <b>{g0}</b>, {rest}. The first day is confirmed when the month is announced; if it begins a day later, every date moves by one day and the times by about a minute. Eid al-Fitr is expected on <b>{geid}</b>."
        tiles = [("Suhoor ends<br>Fajr", T[i0][0]), ("Iftar<br>Maghrib", T[i0][4])]
        first = "First day"; fl = "Hours of fasting"; shortest = "Shortest fast"; longest = "Longest fast"
        hd = ["Day", ("Suhoor ends", "Fajr"), ("Iftar", "Maghrib"), ("Isha", ""), ("Hours of fasting", "")]
        src = K["src"].format(c=city) if official else K["calc"]
        q = [(f"When does Ramadan 2027 begin in {city}?", re.sub("<.*?>", "", exp.split(" Eid")[0])),
             (f"When does suhoor end in {city}?", f"At the Fajr adhan: {t(T[i0][0])} on the first day and {t(T[i1][0])} on the last. Arihna shows Fajr as the end of suhoor and adds no separate Imsak time."),
             (f"What time is iftar in {city}?", f"At the Maghrib adhan: {t(T[i0][4])} on the first day and {t(T[i1][4])} on the last.")]
        rnum = lambda n: f"Ramadan {n}"
        back = f"Today's prayer times in {city}"; allr = "Ramadan timetables for other cities"
        umq = "Arihna adds no separate Imsak time before Fajr." + (" In Ramadan, the Umm al-Qura calendar sets Isha two hours after Maghrib." if cc == "sa" else "")
        ramday = "Ramadan"
    th = "".join(f'<th scope="col">{h}</th>' if isinstance(h, str) else f'<th scope="col">{h[0]}{f"<small>{h[1]}</small>" if h[1] else ""}</th>' for h in hd)
    rows = []
    for n, i in enumerate(R, 1):
        cells = [T[i][0], T[i][4], T[i][5]]
        tds = "".join(f"<td>{C.hm(m, lang)[0]}</td>" for m in cells)
        rows.append(f'<tr data-d="{C.iso(days[i])}"><th scope="row"><b>{rnum(n)}</b><span>{C.gshort(days[i], lang)}</span></th>{tds}<td class="fh">{dur(T[i][4] - T[i][0])}</td></tr>')
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": self_href, "url": self_href, "name": title, "description": desc, "inLanguage": lang, "isPartOf": {"@id": "https://getarihna.com/#site"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "أرحنا" if rtl else "Arihna", "item": "https://getarihna.com/" + ("ar/" if rtl else "")},
            {"@type": "ListItem", "position": 2, "name": "إمساكية رمضان 2027" if rtl else "Ramadan 2027", "item": f"https://getarihna.com/{'ar/' if rtl else ''}ramadan/"},
            {"@type": "ListItem", "position": 3, "name": h1, "item": self_href}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": a, "acceptedAnswer": {"@type": "Answer", "text": b}} for a, b in q]}]}
    tl = "".join(f'<li><span class="n">{a}</span><b>{C.hm(m, lang)[0]}</b><small>{C.hm(m, lang)[1]}</small></li>' for a, m in tiles)
    tl += f'<li><span class="n">{fl}</span><b>{dur(T[i0][4] - T[i0][0])}</b><small>{first}</small></li>'
    others = "".join(f'<a href="../{s}/">{D["names"][s] if rtl else D["cities"][s]["loc"]["name"]}</a>' for s in C.CTRY[cc]["order"] if s != slug)
    S = {"in": "بعد" if rtl else "in", "days": "يومًا" if rtl else "days", "today": "اليوم" if rtl else "Today",
         "suh": "ينتهي السحور بعد {t}" if rtl else "Suhoor ends in {t}", "ift": "الإفطار بعد {t}" if rtl else "Iftar in {t}",
         "pre": "يُتوقع أن يبدأ بعد {n}" if rtl else "Expected to begin in {n}"}
    DATA = [[C.iso(days[i]), T[i][0], T[i][4]] for i in R]
    script = f'''<script>
/* Marks today's row and counts down to the end of suhoor or to iftar, by {C.CTRY[cc]["zone"]} time. Nothing is sent anywhere. */
(function(){{var R={J(DATA)},S={J(S)},AR={"true" if rtl else "false"};
var f=new Intl.DateTimeFormat("en-CA",{{timeZone:"{c["loc"].get("zone") or C.CTRY[cc]["zone"]}",year:"numeric",month:"2-digit",day:"2-digit",hour:"2-digit",minute:"2-digit",second:"2-digit",hourCycle:"h23"}});
function now(){{var p={{}};f.formatToParts(new Date()).forEach(function(x){{p[x.type]=x.value}});return {{d:p.year+"-"+p.month+"-"+p.day,m:(+p.hour)*60+(+p.minute)+(+p.second)/60}}}}
function cl(s){{var h=Math.floor(s/3600),m=Math.floor(s%3600/60);return h+":"+(m<10?"0":"")+m+":"+(s%60<10?"0":"")+s%60}}
function nd(n){{return AR?(n===1?"يوم واحد":n===2?"يومين":(n%100>=3&&n%100<=10)?n+" أيام":n+" يومًا"):(n===1?"1 day":n+" days")}}
var cd=document.getElementById("cd");
function run(){{var n=now(),i=-1;for(var k=0;k<R.length;k++)if(R[k][0]===n.d)i=k;
 [].forEach.call(document.querySelectorAll("#rb tr"),function(r){{r.classList.toggle("now",r.getAttribute("data-d")===n.d)}});
 if(n.d<R[0][0]){{var dd=Math.round((Date.parse(R[0][0])-Date.parse(n.d))/864e5);cd.textContent=S.pre.replace("{{n}}",nd(dd));return}}
 if(i<0){{cd.textContent="";return}}
 var t=R[i];if(n.m<t[1])cd.innerHTML=S.suh.replace("{{t}}","<b>"+cl(Math.round((t[1]-n.m)*60))+"</b>");
 else if(n.m<t[2])cd.innerHTML=S.ift.replace("{{t}}","<b>"+cl(Math.round((t[2]-n.m)*60))+"</b>");
 else if(R[i+1])cd.innerHTML=S.suh.replace("{{t}}","<b>"+cl(Math.round((R[i+1][1]+1440-n.m)*60))+"</b>");else cd.textContent=""}}
run();setInterval(run,1000)}})();
</script>'''
    body = f'''<div class="hero ram">
<div class="scene">{site_art.dusk(len(slug))}</div>
<p class="crumb"><a href="../">{'إمساكية رمضان 2027' if rtl else 'Ramadan 2027'}</a>{'، ' if rtl else ' · '}<a href="{pre}{'ar/' if rtl else ''}prayer-times/{M['hub']}/">{M['ar_h'] if rtl else M['en_h']}</a></p>
<h1>{h1}</h1>
<p class="lead">{lead}</p>
<p class="cd" id="cd" aria-live="polite"></p>
<ul class="times rt3">{tl}</ul>
<p class="exp">{exp}</p>
<span class="src{'' if official else ' calc'}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg><span>{src}</span></span>
</div>
<section aria-labelledby="rt"><h2 id="rt">{'رمضان 1448، يومًا بيوم' if rtl else 'Ramadan 1448, day by day'}</h2><div class="tw"><table class="rt"><thead><tr>{th}</tr></thead><tbody id="rb">{"".join(rows)}</tbody></table></div>
{f'<p class="note">{umq}</p>' if umq else ''}</section>
<section class="cards">
<div class="card"><small>{shortest}</small><b>{words(lo)}</b><span>{rnum(fast.index(lo) + 1)}</span></div>
<div class="card"><small>{longest}</small><b>{words(hi)}</b><span>{rnum(fast.index(hi) + 1)}</span></div>
</section>
{app_box(lang, pre, "ramadan-" + slug)}
<section aria-labelledby="fq"><h2 id="fq">{'أسئلة' if rtl else 'Questions'}</h2>{"".join(f"<details><summary>{a}</summary><p>{b}</p></details>" for a, b in q)}</section>
<section><a class="rl" href="{pre}{'ar/' if rtl else ''}prayer-times/{slug}/"><div><b>{back}</b><span>{'من الفجر إلى العشاء، ومواقيت الأيام الثلاثين القادمة، واتجاه القبلة' if rtl else 'Fajr to Isha, the next 30 days and the Qibla direction'}</span></div><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 6l6 6-6 6"/></svg></a></section>
<section aria-labelledby="oc"><h2 id="oc">{allr}</h2><nav class="cities">{others}</nav></section>
'''
    return head(lang, title, desc, self_href, en_u, ar_u, pre, ld) + body + foot(lang, pre, script)


def hub_page(cc, lang):
    D = C.DATA[cc]; M = C.META[cc]; K = C.CTRY[cc][lang]; rtl = lang == "ar"; days = D["days"]
    hub = M["hub"]; name = M["ar_c"] if rtl else M["en_c"]; nm_h = M["ar_h"] if rtl else M["en_h"]
    pre = "../../../" if rtl else "../../"
    self_href = f"https://getarihna.com/{'ar/' if rtl else ''}prayer-times/{hub}/"
    en_u, ar_u = f"https://getarihna.com/prayer-times/{hub}/", f"https://getarihna.com/ar/prayer-times/{hub}/"
    order = C.CTRY[cc]["order"]
    cn = lambda s: D["names"][s] if rtl else D["cities"][s]["loc"]["name"]
    if rtl:
        title = f"مواقيت الصلاة في {name} اليوم، {M['ar_t']} | أرحنا"
        desc = f"مواقيت الصلاة اليوم في {len(order)} مدن في {name} من {K['auth']}، مع صفحة لكل مدينة وإمساكية رمضان 2027. تطبيق أرحنا مجاني، بلا إعلانات ولا جمع بيانات."
        h1 = f"مواقيت الصلاة في {name}"; today = "مواقيت اليوم"; city_h = "المدينة"; ram_h = "إمساكية رمضان 2027"; oth = "دول أخرى"
    else:
        title = f"Prayer Times in {dict(ae='the UAE', gb='the United Kingdom', us='the United States').get(cc, nm_h)} Today, {M['en_t']} | Arihna"
        desc = f"Today's prayer times in {len(order)} cities in {name} from {K['auth']}, with a page for each city and its Ramadan 2027 timetable. The Arihna app is free, with no ads and no data collected."
        h1 = f"Prayer times in {name}"; today = "Today's times"; city_h = "City"; ram_h = "Ramadan 2027 timetables"; oth = "Other countries"
    keys = [0, 2, 3, 4, 5]
    th = f'<th scope="col">{city_h}</th>' + "".join(f'<th scope="col">{C.NAMES[lang][k]}</th>' for k in keys)
    i0 = 0
    rows = "".join(f'<tr><th scope="row"><a href="../{s}/">{cn(s)}</a></th>' + "".join(f'<td>{C.hm(D["cities"][s]["times"][i0][k], lang)[0]}</td>' for k in keys) + "</tr>" for s in order)
    DATA = {"d": [C.iso(x) for x in days], "g": [C.gshort(x, lang) for x in days], "h": D["hijri"][lang], "t": [[[D["cities"][s]["times"][i][k] for k in keys] for i in range(len(days))] for s in order]}
    others = "".join(f'<a href="../{C.META[o]["hub"]}/">{C.META[o]["ar_h"] if rtl else C.META[o]["en_h"]}</a>' for o in C.CTRY if o != cc)
    ramlinks = "".join(f'<a href="{pre}{"ar/" if rtl else ""}ramadan/{s}/">{cn(s)}</a>' for s in order)
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": self_href, "url": self_href, "name": title, "description": desc, "inLanguage": lang, "isPartOf": {"@id": "https://getarihna.com/#site"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "أرحنا" if rtl else "Arihna", "item": "https://getarihna.com/" + ("ar/" if rtl else "")},
            {"@type": "ListItem", "position": 2, "name": h1, "item": self_href}]}]}
    script = f'''<script>
/* Today's row for every city, by {C.CTRY[cc]["zone"]} time. Nothing is sent anywhere. */
(function(){{var X={J(DATA)};var f=new Intl.DateTimeFormat("en-CA",{{timeZone:"{C.CTRY[cc]["zone"]}",year:"numeric",month:"2-digit",day:"2-digit"}});
var d=f.format(new Date()),i=X.d.indexOf(d);if(i<1)return;var suf={J(["AM", "PM"] if lang == "en" else ["ص", "م"])};
function hm(m){{var h=Math.floor(m/60),mi=m%60;return (h%12||12)+":"+(mi<10?"0":"")+mi}}
document.getElementById("hd").textContent=X.g[i]+{J('، ' if rtl else ' · ')}+X.h[i];
[].forEach.call(document.querySelectorAll("#hb tr"),function(r,c){{[].forEach.call(r.querySelectorAll("td"),function(td,k){{td.textContent=hm(X.t[c][i][k])}})}})}})();
</script>'''
    body = f'''<div class="hero ph"><div class="art" style="background-image:url({pre}img/v11/{cc}.webp)"></div><div class="tx">
<img class="fl" src="{pre}img/v11/flags/{FLAG[cc]}.svg" alt="" width="30" height="21">
<h1>{h1}</h1>
<p class="lead">{K["a1"]}</p>
<span class="src{'' if K['src'] else ' calc'}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg><span>{K["auth"][0].upper() + K["auth"][1:] if not rtl else K["auth"]}</span></span>
</div></div>
<section aria-labelledby="td"><h2 id="td">{today}</h2><p class="note" id="hd" style="margin:0 2px 10px">{C.gshort(days[0], lang)}{'، ' if rtl else ' · '}{html.escape(D["hijri"][lang][0])}</p><div class="tw"><table class="ht"><thead><tr>{th}</tr></thead><tbody id="hb">{rows}</tbody></table></div></section>
<section aria-labelledby="rm"><h2 id="rm">{ram_h}</h2><nav class="cities">{ramlinks}</nav></section>
{app_box(lang, pre, "hub-" + hub, False)}
<section aria-labelledby="oc"><h2 id="oc">{oth}</h2><nav class="cities">{others}</nav></section>
'''
    return head(lang, title, desc, self_href, en_u, ar_u, pre, ld) + body + foot(lang, pre, script)


def ramadan_index(lang):
    rtl = lang == "ar"; pre = "../../" if rtl else "../"
    self_href = f"https://getarihna.com/{'ar/' if rtl else ''}ramadan/"
    if rtl:
        title = "إمساكية رمضان 2027: السحور والإفطار في 40 مدينة | أرحنا"
        desc = "إمساكية رمضان 1448 (2027) لأربعين مدينة في الإمارات والسعودية ومصر وبريطانيا والولايات المتحدة وكندا: نهاية السحور والإفطار وساعات الصيام لكل يوم. تطبيق أرحنا مجاني، بلا إعلانات ولا جمع بيانات."
        h1 = "إمساكية رمضان 2027"; lead = "نهاية السحور عند الفجر والإفطار عند المغرب، لكل يوم من رمضان 1448، من مصدر كل بلد. يُتوقع أن يبدأ رمضان يوم الاثنين 8 فبراير 2027، ويُعتمد أوله عند إعلانه."
    else:
        title = "Ramadan 2027 Timetables: Suhoor and Iftar in 40 Cities | Arihna"
        desc = "Ramadan 1448 (2027) timetables for 40 cities in the UAE, Saudi Arabia, Egypt, the UK, the US and Canada: when suhoor ends, iftar and the hours of fasting for every day. The Arihna app is free, with no ads and no data collected."
        h1 = "Ramadan 2027 timetables"; lead = "Suhoor ends at Fajr and iftar is at Maghrib, for every day of Ramadan 1448, from each country's own source. Ramadan is expected to begin on Monday 8 February 2027; the first day is confirmed when it is announced."
    grp = ""
    for cc in C.CTRY:
        D = C.DATA[cc]; M = C.META[cc]
        links = "".join(f'<a href="{s}/">{D["names"][s] if rtl else D["cities"][s]["loc"]["name"]}</a>' for s in C.CTRY[cc]["order"])
        grp += f'<section class="grp"><h2><img src="{pre}img/v11/flags/{FLAG[cc]}.svg" alt="" width="24" height="17">{M["ar_h"] if rtl else M["en_h"]}</h2><nav class="cities">{links}</nav></section>'
    ld = {"@context": "https://schema.org", "@type": "WebPage", "@id": self_href, "url": self_href, "name": title, "description": desc, "inLanguage": lang}
    body = f'<div class="hero ram"><div class="scene">{site_art.dusk(3)}</div><h1>{h1}</h1><p class="lead">{lead}</p></div>{grp}{app_box(lang, pre, "ramadan-index")}'
    return head(lang, title, desc, self_href, "https://getarihna.com/ramadan/", "https://getarihna.com/ar/ramadan/", pre, ld) + body + foot(lang, pre)


def w(path, s):
    os.makedirs(os.path.dirname(path), exist_ok=True); open(path, "w", encoding="utf-8").write(s)


def build():
    n = 0
    for cc in C.CTRY:
        for lang in ("en", "ar"):
            a = "ar/" if lang == "ar" else ""
            w(f"{a}prayer-times/{C.META[cc]['hub']}/index.html", hub_page(cc, lang)); n += 1
            for slug in C.CTRY[cc]["order"]:
                w(f"{a}ramadan/{slug}/index.html", ramadan_page(cc, slug, lang)); n += 1
    for lang in ("en", "ar"):
        w(("ar/" if lang == "ar" else "") + "ramadan/index.html", ramadan_index(lang)); n += 1
    print("wrote", n, "Ramadan and hub pages")
