"""Synchronize the static site shell. Run from the repository root with Python 3."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
MARK = '<svg aria-hidden="true" viewBox="0 0 40 40" width="36" height="36"><path fill="currentColor" d="M1 39V1H22C44 1 44 29 22 29H14V19H21C29 19 29 11 21 11H12V32Z"/></svg>'
SOCIAL = [('GitHub', 'https://github.com/pataki2003'), ('Instagram', 'https://www.instagram.com/pataky.jpg'), ('Facebook', 'https://www.facebook.com/benceattila.pataki')]
LEGAL = [('/adatkezelesi-tajekoztato', 'Adatkezelési tájékoztató','Privacy notice'),('/szolgaltatasi-feltetelek','Szolgáltatási feltételek','Terms of service'),('/cookie-tajekoztato','Cookie tájékoztató','Cookie notice'),('/impresszum','Impresszum','Legal notice')]


def shell(en, routes):
    lang = 'en' if en else 'hu'
    home = '/en/' if en else '/'
    def tr(hu, eng):
        return eng if en else hu
    labels = [tr('Munkák','Work'),tr('Szolgáltatások','Services'), tr('Árak','Pricing'),tr('Rólam','About'),'Blog',tr('Kapcsolat','Contact')]
    links = [home + tr('projektek','projects'),home + '#services',home + tr('arazas','pricing'),home + '#about',home + 'blog',home + tr('kapcsolat','contact')]
    def link(url, label):
        active = ' aria-current="page"' if routes[lang] == url else ''
        return f'<a href="{url}"{active}>{label}</a>'
    anchors = [link(a,b) for a,b in zip(links,labels)]
    logo = f'<a class="wordmark" href="{home}">{MARK}<span>Pataki Dev</span></a>'
    switch = '<div class="languages" role="group" aria-label="'+tr('Nyelvválasztó','Language')+'">' + '<span aria-hidden="true">/</span>'.join(
        f'<a hreflang="{key}" lang="{key}" data-lang-url="{routes[key]}" href="{routes[key]}"'+
        (' aria-current="true"' if key == lang else '') +f'>{key.upper()}</a>' for key in ('hu','en')) + '</div>'
    skip = tr('Ugrás a tartalomra','Skip to content')
    main_nav = tr('Fő navigáció','Main navigation')
    mobile = tr('Mobil navigáció','Mobile navigation')
    header = f"""    <a class="skip" href="#main">{skip}</a>
    <header class="masthead">
      <div class="wrap mast-inner">
        {logo}
        <nav id="siteNav" aria-label="{main_nav}">{' '.join(anchors[:-1])}</nav>
        <div class="tools">
          {switch}
          <button type="button" class="theme-switch" id="themeToggle" aria-label="{tr('Téma váltása','Switch theme')}"></button>
          <a class="button" href="{links[-1]}">{labels[-1]}</a>
          <button type="button" class="menu-icon" id="navToggle" aria-label="{tr('Menü megnyitása','Open menu')}" aria-expanded="false" aria-controls="mobileNavOverlay"><span></span><span></span></button>
        </div>
      </div>
    </header>
    <dialog id="mobileNavOverlay" aria-label="{mobile}">
      <div class="wrap mobile-top">{logo}
        <button type="button" id="mobileNavClose" class="menu-icon" aria-label="{tr('Menü bezárása','Close menu')}" autofocus><span></span><span></span></button>
      </div>
      <nav class="wrap mobile-links" aria-label="{mobile}">{' '.join(anchors)}</nav>
      <div class="wrap mobile-end">{switch}</div>
    </dialog>"""
    company = tr('Weboldalak és egyedi rendszerek','Websites and custom software')
    media = ' '.join(f'<a href="{url}" target="_blank" rel="noopener noreferrer">{name}</a>' for name,url in SOCIAL)
    legal = ' '.join(link(url,tr(hu,eng)) for url,hu,eng in LEGAL)
    footer = f"""    <footer class="end">
      <div class="wrap end-grid">
        <div class="end-brand">{logo}<p>{company}</p></div>
        <nav aria-label="{tr('Oldalak','Pages')}"><h2 class="eyebrow">{tr('Oldalak','Pages')}</h2>{link(home,tr('Kezdőlap','Home'))} {' '.join(anchors)}</nav>
        <nav aria-label="{tr('Közösség','Social')}"><h2 class="eyebrow">{tr('Közösség','Social')}</h2>{media}</nav>
        <nav aria-label="{tr('Jogi','Legal')}"><h2 class="eyebrow">{tr('Jogi','Legal')}</h2>{legal}</nav>
      </div>
      <div class="wrap end-note"><span>© 2026 Pataki Attila Bence</span><a href="#top">{tr('Vissza az elejére','Back to top')} ↑</a></div>
    </footer>"""
    return header, footer


def page_style(p):
    if p.name == 'index.html':
        return 'home'
    if p.name in ('arazas.html','pricing.html','kapcsolat.html','contact.html'):
        return 'quote'
    if p.name in ('projektek.html','projects.html') or p.parent.name == 'projects':
        return 'work'
    return 'pages'


def sync(p):
    source = p.read_text(encoding="utf-8")
    en = p.relative_to(ROOT).parts[0] == 'en'
    routes = dict(re.findall(r'(?:data-lang-btn|hreflang)="(hu|en)"[^>]*?data-lang-url="([^"]+)"',source))
    assert routes.keys() == {'hu','en'}, p
    header, footer = shell(en,routes)
    style = page_style(p)
    head = source.split('</head>')[0]
    head = re.sub(r'data-theme="dark"', 'data-theme="light"',head)
    head = re.sub(r'\s*<link\b(?=[^>]+(?:fonts\.googleapis|fonts\.gstatic|/assets/styles/|assets/styles/|/assets/fonts/|favicon\.|apple-touch-icon))[^>]*>', '', head)
    head = re.sub(r'\s*<meta name="theme-color"[^>]*>', '',head)
    head = re.sub(r'\s*<script>.*?</script>', '',head,flags=re.S).rstrip()
    head += f"""
    <link rel="icon" type="image/svg+xml" href="/favicon.svg?v=4">
    <link rel="alternate icon" href="/favicon.ico?v=4">
    <link rel="apple-touch-icon" href="/apple-touch-icon.png?v=4">
    <meta name="theme-color" content="#faf9f5">
    <script>
      try {{
        if (localStorage.getItem('theme') === 'dark') document.documentElement.dataset.theme = 'dark';
      }} catch {{}}
    </script>
    <link rel="preload" href="/assets/fonts/dm-sans-bold.woff2" as="font" type="font/woff2" crossorigin>
    <link rel="preload" href="/assets/fonts/fraunces-italic.woff2" as="font" type="font/woff2" crossorigin>
    <link rel="stylesheet" href="/assets/styles/base.css">
    <link rel="stylesheet" href="/assets/styles/{style}.css">
  </head>"""
    main = re.search(r'<main\b.*?</main>', source, re.S).group()
    main = re.sub(r'\s*<footer\b.*?</footer>', '',main,flags=re.S)
    if 'id="main"' not in main.split('>')[0]:
        main=main.replace('<main','<main id="main"',1)
    modules = ['main']
    if p.name in ('arazas.html','pricing.html'):
        modules.append('pricing-calculator')
    if style=='home':
        modules.append('showcase')
    scripts='\n'.join(f'    <script type="module" src="/assets/scripts/{s}.js"></script>' for s in modules)
    content=f'{head}\n  <body id="top">\n{header}\n    {main}\n{footer}\n{scripts}\n  </body>\n</html>\n'
    if content != source:
        p.write_text(content, encoding='utf-8')


if __name__ == '__main__':
    for path in sorted(ROOT.rglob('*.html')):
        if '.git' not in path.parts:
            sync(path)
