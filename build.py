# Собирает внутренние страницы портфолио из index.html.
# Правим только index.html, потом запускаем: python build.py
# Страница показывает блоки, у которых в data-pages есть её имя.
import re, pathlib

root = pathlib.Path(__file__).parent
src = (root / 'index.html').read_text(encoding='utf-8')

PAGES = {
    'video': 'ИИ-видео — Davydov AI: рекламные ролики и кино на нейросетях',
    'sites': 'Сайты — Davydov AI: лендинги, корпоративные сайты и платформы',
    'apps': 'Приложения и AI-сервисы — Davydov AI',
}

for page, title in PAGES.items():
    s = src.replace('<body data-page="home">', f'<body data-page="{page}">', 1)
    s = re.sub(r'<title>.*?</title>', f'<title>{title}</title>', s, count=1)
    s = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{title}">', s, count=1)
    s = s.replace('<meta property="og:url" content="https://davydovserg.github.io/Portfolio-D/">',
                  f'<meta property="og:url" content="https://davydovserg.github.io/Portfolio-D/{page}.html">')
    # ссылки на разделы главной ведут на главную
    for anchor in ('services', 'certs', 'top'):
        s = s.replace(f'href="#{anchor}"', f'href="index.html#{anchor}"')
    s = s.replace('aria-label="Davydov AI, наверх"', 'aria-label="Davydov AI, на главную"')
    # активный пункт меню
    s = s.replace(f'data-nav="{page}"', f'data-nav="{page}" class="cur"')
    # шоурил главной на внутренних страницах не грузим
    s = s.replace('src="video/hero-reel.mp4" poster="video/hero-reel.jpg" autoplay',
                  'poster="video/hero-reel.jpg"')
    s = s.replace('src="video/hero-reel-tall.mp4" ', '')
    # на странице роликов сначала сетка работ, потом кейс торгпредства
    if page == 'video':
        tp = re.search(r'<section class="tp" id="torgpred".*?</section>\s*', s, re.S).group(0)
        s = s.replace(tp, '', 1)
        s = re.sub(r'(<section class="reel" id="reel".*?</section>\s*)', lambda m: m.group(1) + tp, s, count=1, flags=re.S)
    (root / f'{page}.html').write_text(s, encoding='utf-8')
    print('ok', page)
