# Собирает внутренние страницы портфолио из index.html.
# Правим только index.html, потом запускаем: python build.py
# Страница показывает блоки, у которых в data-pages есть её имя.
import re, pathlib

root = pathlib.Path(__file__).parent
src = (root / 'index.html').read_text(encoding='utf-8')

PAGES = {
    'video': 'ИИ-видео — KADR: рекламные ролики и кино на нейросетях',
    'sites': 'Сайты — KADR: лендинги, корпоративные сайты и платформы',
    'apps': 'Приложения и AI-сервисы — KADR',
}

for page, title in PAGES.items():
    s = src.replace('<body data-page="home">', f'<body data-page="{page}">', 1)
    s = re.sub(r'<title>.*?</title>', f'<title>{title}</title>', s, count=1)
    # ссылки на разделы главной ведут на главную
    for anchor in ('services', 'certs', 'top'):
        s = s.replace(f'href="#{anchor}"', f'href="index.html#{anchor}"')
    s = s.replace('aria-label="KADR, наверх"', 'aria-label="KADR, на главную"')
    # активный пункт меню
    s = s.replace(f'data-nav="{page}"', f'data-nav="{page}" class="cur"')
    # шоурил главной на внутренних страницах не грузим
    s = s.replace('src="video/showreel-wide.mp4" poster="video/showreel-wide.jpg" autoplay',
                  'poster="video/showreel-wide.jpg"')
    (root / f'{page}.html').write_text(s, encoding='utf-8')
    print('ok', page)
