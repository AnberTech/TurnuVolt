"""Takım sayısına göre hazır fikstür sayfaları (3–32 takım): /<fx_slug>/<slug>/

Metinler: _src/teams/<dil>.json. Yer tutucular Python str.format biçimindedir: {n} takım sayısı, {m} tek devre maç,
{dm} rövanşlı maç, {w} hafta, {w2} rövanşlı hafta, {pw} haftada maç, {kom} eleme maçı, {kor} eleme turu, {byes} bay,
{p} 2'nin kuvveti, {fr} ilk turda oynayan takım, {n1} n-1, {games} uygulamadaki oyun sayısı.
"""
import html
import json
import math
import urllib.parse

import guide_page

RANGE = range(3, 33)
# Aramada listelenen takım sayıları (22.12.2026: 30 benzer sayfanın çoğunu Google dizine almadı; en çok aranan sayılar kalır,
# diğerleri yayında ama noindex, site haritasında yok).
LISTED_N = (4, 6, 8, 10, 12, 14, 16, 18, 20)
# Yalnız arama motorlarına açık dillerde (tr, en): sayfadaki fikstüre takım adlarını yazma alanı
OPT = ['names_label', 'names_ph', 'names_hint']
REQ = ['slug', 'name', 'title', 'desc', 'h1', 'lead_even', 'lead_odd', 'facts', 'cta_h2', 'cta_p', 'cta_league', 'cta_ko',
       'sched_h2', 'sched_p', 'bye_h2', 'bye_p', 'ko_h2', 'ko_p_pow', 'ko_p_bye', 'ko_round_row', 'ko_round_row_one', 'groups_h2', 'groups_p',
       'group_row', 'table_h2', 'table_p', 'table_link', 'faq_h2', 'faq', 'faq_weeks_even', 'faq_weeks_odd', 'faq_ko_pow',
       'faq_ko_bye', 'app_h2', 'app_p', 'app_btn', 'others_h2', 'lang']

EXTRA_CSS = '''.facts{display:grid;grid-template-columns:repeat(2,1fr);gap:10px;margin:0 0 8px;padding:0;list-style:none}
.facts li{padding:14px 14px 12px;border-radius:14px;background:var(--card);border:1px solid var(--line)}
.facts b{display:block;font:800 28px/1 var(--f-head);color:var(--acc)}.facts span{font:400 13px/1.3 var(--f-ui);color:var(--muted)}
.btns{display:flex;flex-wrap:wrap;gap:10px;justify-content:center}.btn.ghost{background:transparent;color:var(--acc)!important;border:1px solid var(--acc)}
.names{text-align:start;margin:0 0 14px}.names label{display:block;font:600 14px/1.3 var(--f-ui);margin:0 0 6px}
.names textarea{box-sizing:border-box;width:100%;min-height:118px;padding:10px 12px;border-radius:12px;border:1px solid var(--line);background:var(--card);color:var(--ink);font:400 16px/1.45 var(--f-ui);resize:vertical}
.names small{display:block;margin-top:6px;font:400 13px/1.4 var(--f-ui);color:var(--muted)}
.sched{display:grid;gap:10px;margin-top:14px}
.rc{border-radius:14px;background:var(--card);border:1px solid var(--line);padding:12px 12px 10px}
.rc h3{margin:0 0 8px;font:700 14px/1 var(--f-ui);letter-spacing:.08em;text-transform:uppercase;color:var(--acc)}
.rc ol{list-style:none;margin:0;padding:0;display:grid;gap:4px}
.rc li{display:grid;grid-template-columns:1fr auto 1fr;gap:8px;align-items:center;padding:6px 10px;border-radius:9px;background:var(--soft);font:400 15px/1.3 var(--f-ui)}
.rc li .h{text-align:end}.rc li .v{font:700 10px/1 var(--f-ui);letter-spacing:.14em;color:var(--muted)}
.rc li.bye{display:block;text-align:center;color:var(--muted);background:transparent;border:1px dashed var(--line)}
.rounds{margin:10px 0 0;padding-inline-start:20px}.rounds li{margin:2px 0}
.nums{display:flex;flex-wrap:wrap;gap:8px}.nums a{display:inline-grid;place-items:center;min-width:44px;height:40px;padding:0 10px;border-radius:10px;
  border:1px solid var(--line);background:var(--card);color:var(--ink);text-decoration:none;font:600 15px/1 var(--f-ui)}
.nums a[aria-current]{background:var(--acc);color:#070B10;border-color:var(--acc)}
@media (min-width:640px){.facts{grid-template-columns:repeat(3,1fr)}.sched{grid-template-columns:1fr 1fr}}'''


# Yazılan adları sayfadaki fikstüre ve düğmelerin bağlantılarına işler; hiçbir yere veri göndermez
NAMES_JS = '''<script>(function(){var D=document,a=D.getElementById('adlar'),T=JSON.parse(a.dataset.t),b=[].slice.call(D.querySelectorAll('[data-f]'));
function ciz(){var v=a.value.split(/\\r?\\n/).map(function(x){return x.replace(/[|\\s]+/g,' ').trim()}),n=T.map(function(x,i){return v[i]||x});
[].forEach.call(D.querySelectorAll('[data-k]'),function(s){var x=n[+s.dataset.k];s.textContent=s.dataset.b?s.dataset.b.replace('%s',function(){return x}):x});
b.forEach(function(l){l.href=l.href.split('?')[0]+'?t='+n.map(encodeURIComponent).join('|')+'&f='+l.dataset.f})}
a.addEventListener('input',ciz);if(a.value)ciz()})()</script>'''


def e(s):
    return html.escape(str(s), quote=True)


def plural_cat(code, n):
    """Sayıdan sonra gelen ismin biçimi (CLDR'nin sadeleştirilmiş hali; yalnız 3–32 için)."""
    b = code.split('-')[0]
    if n == 1:
        return 'one'
    if b in ('ru', 'uk'):
        return 'one' if n % 10 == 1 and n % 100 != 11 else 'few' if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14 else 'many'
    if b == 'pl':
        return 'few' if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14 else 'many'
    if b == 'cs':
        return 'few' if 2 <= n <= 4 else 'many'
    if b == 'ro':
        return 'few' if 2 <= n % 100 <= 19 else 'many'
    if b == 'ar' and n == 2:
        return 'two'
    if b == 'ar':
        return 'few' if 3 <= n % 100 <= 10 else 'many'
    return 'many'


def check(code, t):
    errs = [f'eksik: {k}' for k in REQ if k not in t]
    extra = set(t) - set(REQ) - {'_note', 'plural'} - set(OPT)
    if extra:
        errs.append(f'bilinmeyen anahtar: {sorted(extra)}')
    if not errs:
        if not (isinstance(t['facts'], list) and len(t['facts']) == 6):
            errs.append('facts: 6 etiket olmalı')
        if not (isinstance(t['faq'], list) and len(t['faq']) == 4 and all(isinstance(p, list) and len(p) == 2 for p in t['faq'])):
            errs.append('faq: 4 adet [soru, cevap] olmalı')
        try:
            for n in (3, 7, 8, 9, 21, 22):
                v = nums(n, 80, code, t)
                for k in REQ:
                    x = t[k]
                    for s in (x if isinstance(x, list) else [x]):
                        for y in (s if isinstance(s, list) else [s]):
                            y.format(**v, name='X', k=1, g=2, s=4, gm=12, q=4, qm=3, url='u')
        except (KeyError, IndexError, ValueError) as ex:
            errs.append(f'bozuk yer tutucu: {ex}')
        for n in RANGE:
            if len(t['title'].format(**nums(n, 80, code, t))) > 65:
                errs.append(f'title {n}: 65 karakterden uzun')
                break
    return errs


def nums(n, games, code='en', t=None):
    P = (t or {}).get('plural') or {}

    def pl(noun, x):
        f = P.get(noun) or {}
        return (f.get(plural_cat(code, x)) or f.get('many') or '{x}').format(x=x)
    p = 1
    while p < n:
        p *= 2
    w = n - 1 if n % 2 == 0 else n
    return {'n': n, 'n1': n - 1, 'm': n * (n - 1) // 2, 'dm': n * (n - 1), 'w': w, 'w2': 2 * w, 'pw': n // 2,
            'kom': n - 1, 'kor': int(math.log2(p)), 'byes': p - n, 'p': p, 'fr': n - (p - n), 'games': games,
            'nt': pl('team', n), 'byt': pl('team', p - n), 'pwg': pl('game', n // 2)}


def group_options(n):
    out = []
    for g in range(2, 9):
        if n % g == 0 and 3 <= n // g <= 6 and (2 * g) in (4, 8, 16):
            s = n // g
            out.append({'g': g, 's': s, 'gm': g * s * (s - 1) // 2, 'q': 2 * g, 'qm': 2 * g - 1})
    return out


def build(*, codes, TP, T, A, LANG, SITE, lang_dir, fx_url, home_url, guide_url, league_rounds, fmt, theme_css, analytics, listed,
          extra_head, icon, org, write, root, stores):
    """Her dil ve takım sayısı için sayfa üretir; üretilen (kod, n) -> url sözlüğünü döndürür."""
    def url(c, n):
        return fx_url(c, T) + TP[c]['slug'].format(n=n) + '/'

    names = {c: LANG[c][2] for c in codes}
    games = len(A['games'])
    for c in codes:
        t, tt, app = TP[c], T[c], A['langs'][c]
        s = app['strings']

        def rname(size):
            return {2: s['Bracket.final'], 4: s['Bracket.semiFinal'], 8: s['Bracket.quarterFinal']}.get(size) or fmt(s['Bracket.roundOfFormat'], size)

        for n in RANGE:
            v = nums(n, games, c, t)
            u = url(c, n)
            teams = [f'{app["teamWord"]} {i}' for i in range(1, n + 1)]
            no = {x: i for i, x in enumerate(teams)}
            acik = c in listed
            adli = acik and all(k in t for k in OPT)
            at = lambda x: f' data-k="{no[x]}"' if adli else ''
            q = lambda f: fx_url(c, T) + '?' + urllib.parse.urlencode({'t': '|'.join(teams), 'f': f}, safe='|')
            F = lambda key, **kw: t[key].format(**v, **kw)
            # lig programı
            sched = ''
            for k, (ms, bye) in enumerate(league_rounds(teams)):
                li = ''.join(f'<li><span class="h"{at(h)}>{e(h)}</span><span class="v">VS</span><span class="a"{at(a)}>{e(a)}</span></li>' for h, a in ms)
                if bye:
                    b_at = f'{at(bye)} data-b="{e(tt["fx_bye_row"])}"' if adli else ''
                    li += f'<li class="bye"{b_at}>{e(fmt(tt["fx_bye_row"], bye))}</li>'
                sched += f'<div class="rc"><h3>{e(fmt(tt["fx_week"], k + 1))}</h3><ol>{li}</ol></div>'
            # eleme turları
            rows, size = [], v['p']
            first = (n - v['byes']) // 2
            while size >= 2:
                kk = first if size == v['p'] else size // 2
                rows.append(F('ko_round_row_one' if kk == 1 else 'ko_round_row', name=rname(size), k=kk))
                size //= 2
            ko_p = F('ko_p_pow') if v['byes'] == 0 else F('ko_p_bye')
            groups = ''
            opts = group_options(n)
            if opts:
                groups = (f'<h2>{e(F("groups_h2"))}</h2><p>{e(F("groups_p"))}</p><ul class="rounds">' +
                          ''.join(f'<li>{e(F("group_row", **o))}</li>' for o in opts) + '</ul>')
            facts_vals = [v['m'], v['w'], v['pw'], v['dm'], v['kom'], v['kor']]
            facts = ''.join(f'<li><b>{x}</b><span>{e(lbl)}</span></li>' for x, lbl in zip(facts_vals, t['facts']))
            faq = [[t['faq'][0][0].format(**v), t['faq'][0][1].format(**v)],
                   [t['faq'][1][0].format(**v), F('faq_weeks_even') if n % 2 == 0 else F('faq_weeks_odd')],
                   [t['faq'][2][0].format(**v), t['faq'][2][1].format(**v) + ' ' + (F('faq_ko_pow') if v['byes'] == 0 else F('faq_ko_bye'))],
                   [t['faq'][3][0].format(**v), t['faq'][3][1].format(**v)]]
            faq_html = ''.join(f'<details><summary>{e(a)}</summary><p>{e(b)}</p></details>' for a, b in faq)
            others = ''.join(f'<a href="{url(c, k)}"{" aria-current=" + chr(34) + "page" + chr(34) if k == n else ""}>{k}</a>' for k in RANGE)
            if acik and n in LISTED_N:
                alts = ''.join(f'<link rel="alternate" hreflang="{x}" href="{url(x, n)}">\n' for x in listed)
                alts += f'<link rel="alternate" hreflang="x-default" href="{url("en" if "en" in listed else listed[0], n)}">\n'
            else:
                alts = '<meta name="robots" content="noindex,follow">\n'
            adlar = (f'<div class="names"><label for="adlar">{e(F("names_label"))}</label><textarea id="adlar" rows="4" spellcheck="false" '
                     f'placeholder="{e(t["names_ph"])}" data-t="{e(json.dumps(teams, ensure_ascii=False))}"></textarea><small>{e(F("names_hint"))}</small></div>') if adli else ''
            menu = ''
            if len(codes) > 1:
                # açık sayfadan noindex'li dil sayfasına link verme; o dilin ana fikstür sayfasına git (27.12.2026)
                hedef = lambda x: fx_url(x, T) if acik and n in LISTED_N and x not in listed else url(x, n)
                links = ''.join(f'<a href="{hedef(x)}" hreflang="{x}" lang="{x}"{" aria-current=" + chr(34) + "page" + chr(34) if x == c else ""}>'
                                f'{e(names[x])}</a>' for x in codes)
                menu = f'<details class="lm"><summary aria-label="{e(t["lang"])}">{e(c.split("-")[0].upper())} ▾</summary><nav>{links}</nav></details>'
            title, desc = F('title'), F('desc')
            graph = [org,
                     {'@type': 'WebPage', '@id': u + '#page', 'url': u, 'name': title, 'description': desc, 'inLanguage': c,
                      'publisher': {'@id': org['@id']}, 'isPartOf': {'@id': SITE + '#website'}},
                     {'@type': 'BreadcrumbList', 'itemListElement': [
                         {'@type': 'ListItem', 'position': 1, 'name': 'TurnuVolt', 'item': home_url(c)},
                         {'@type': 'ListItem', 'position': 2, 'name': tt['fx_name'], 'item': fx_url(c, T)},
                         {'@type': 'ListItem', 'position': 3, 'name': F('name'), 'item': u}]},
                     {'@type': 'FAQPage', '@id': u + '#faq', 'inLanguage': c, 'mainEntity': [
                         {'@type': 'Question', 'name': a, 'acceptedAnswer': {'@type': 'Answer', 'text': b}} for a, b in faq]}]
            ld = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
            table_url = guide_url(c, 'table') if guide_url else ''
            table_link = f' <a href="{table_url}">{e(t["table_link"])}</a>' if table_url else ''
            page = f'''<!doctype html>
<html lang="{c}" dir="{LANG[c][1]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{u}">
{alts}<meta property="og:type" content="article">
<meta property="og:site_name" content="TurnuVolt">
<meta property="og:url" content="{u}">
<meta property="og:locale" content="{LANG[c][3]}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}assets/img/og-{c.lower()}.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{icon}">
{extra_head}<style>{theme_css}
{guide_page.CSS}
{EXTRA_CSS}</style>
{analytics}<script type="application/ld+json">{ld}</script>
</head>
<body>
<header class="top"><a class="brand" href="{home_url(c)}">TurnuVolt</a>{menu}</header>
<main>
<p class="crumbs"><a href="{home_url(c)}">TurnuVolt</a> <span aria-hidden="true">›</span> <a href="{fx_url(c, T)}">{e(tt["fx_name"])}</a> <span aria-hidden="true">›</span> {e(F("name"))}</p>
<h1>{e(F("h1"))}</h1>
<p class="lead">{e(F("lead_even") if n % 2 == 0 else F("lead_odd"))}</p>
<ul class="facts">{facts}</ul>
<section class="box cta"><h2>{e(F("cta_h2"))}</h2><p>{e(F("cta_p"))}</p>
{adlar}<div class="btns"><a class="btn" data-f="league" rel="nofollow" data-goatcounter-click="tv/{c.lower()}/takim-{n}-lig" href="{e(q("league"))}">{e(F("cta_league"))}</a>
<a class="btn ghost" data-f="knockout" rel="nofollow" data-goatcounter-click="tv/{c.lower()}/takim-{n}-eleme" href="{e(q("knockout"))}">{e(F("cta_ko"))}</a></div></section>
<h2>{e(F("sched_h2"))}</h2><p>{e(F("sched_p"))}</p>
<div class="sched">{sched}</div>
{f'<h2>{e(F("bye_h2"))}</h2><p>{e(F("bye_p"))}</p>' if n % 2 else ''}
<h2>{e(F("ko_h2"))}</h2><p>{e(ko_p)}</p><ol class="rounds">{''.join(f"<li>{e(r)}</li>" for r in rows)}</ol>
{groups}
<h2>{e(F("table_h2"))}</h2><p>{e(F("table_p"))}{table_link}</p>
<section class="faq"><h2>{e(F("faq_h2"))}</h2>{faq_html}</section>
<section class="box cta"><h2>{e(F("app_h2"))}</h2><p>{e(F("app_p"))}</p><a class="btn" href="{home_url(c)}">{e(F("app_btn"))}</a></section>
<section><h2>{e(F("others_h2"))}</h2><nav class="nums">{others}</nav></section>
</main>
<footer>© 2026 TurnuVolt · <a href="https://anbertech.app/">AnberTech</a></footer>
{NAMES_JS if adli else ''}</body>
</html>
'''
            write(f'{root}/{lang_dir(c)}{tt["fx_slug"]}/{t["slug"].format(n=n)}/index.html', page)
    return url
