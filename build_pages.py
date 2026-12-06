"""Build only the listed public files. Run from the repository root."""
from pathlib import Path
import os, shutil
from urllib.parse import urlsplit

src, out = Path('dist'), Path('pages-out')
live = os.getenv('WEGBAHN_LIVE') == '1' and os.getenv('CF_PAGES_BRANCH') == 'main'
origin = 'https://wegbahn.com' if live else os.getenv('CF_PAGES_URL','http://127.0.0.1:8274').rstrip('/')
u = urlsplit(origin)
if origin != 'http://127.0.0.1:8274' and not (u.scheme=='https' and u.hostname and (u.hostname.endswith('.pages.dev') or u.hostname=='wegbahn.com') and origin=='https://'+u.hostname):
    raise ValueError('Unexpected deployment URL')
files = """index.html contact.html main.js contact.js style.css numerals.css contact.css""".split()
files += ['assets/'+x for x in """woof.webp clay.webp development.webp hands.webp icon.svg logo-320.png
logo-header-white.png noto-serif-jp-500.woff2 noto-serif-jp-OFL.txt service-creative-poster.webp
service-transformation-poster.webp silk.webp wood.webp""".split()]
allowed=set(files+['works.html','404.html','_headers','robots.txt']+(['sitemap.xml'] if live else []))
if out.is_symlink() or any(p.is_symlink() or (p.is_file() and p.relative_to(out).as_posix() not in allowed) for p in out.rglob('*')):
    raise ValueError('Use a clean pages-out directory')
(out/'assets').mkdir(parents=True,exist_ok=True)
for f in files:
    shutil.copyfile(src/f,out/f)
home=out/'index.html'
s=home.read_text()
old=s.split('property="og:image" content="',1)[1].split('"',1)[0]
if s.count(old)!=1:
    raise ValueError('Review og:image source')
meta='<meta property="og:type" content="website">'
if live:
    meta+='<link rel="canonical" href="https://wegbahn.com/"><meta property="og:url" content="https://wegbahn.com/">'
    (out/'sitemap.xml').write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://wegbahn.com/</loc></url><url><loc>https://wegbahn.com/works</loc></url></urlset>\n')
else:
    meta+='<meta name="robots" content="noindex,nofollow">'
home.write_text(s.replace(old,origin+'/assets/wood.webp').replace('</head>',meta+'\n</head>'))
(out/'robots.txt').write_text('User-agent: *\nAllow: /\n'+('Sitemap: https://wegbahn.com/sitemap.xml\n' if live else ''))
(out/'_headers').write_text('/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n'+('' if live else '  X-Robots-Tag: noindex, nofollow\n'))
(out/'404.html').write_text('''<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>ページが見つかりません｜Wegbahn</title><style>body{background:#111;color:white;margin:12vh 8vw;font:1rem/2 sans-serif}h1{font-size:clamp(1.4rem,4vw,3rem)}a{color:inherit}</style><main>Wegbahn　/　404<h1>ページが見つかりません</h1><a href="/">トップページに戻る</a></main></html>''')
print('production' if live else 'preview',origin,len(allowed),'files')

# Share the portfolio markup so the index and archive stay consistent.
cards=s.split('<div class="portfolio">',1)[1].split('<a class="allworks"',1)[0]
seo='<link rel="canonical" href="https://wegbahn.com/works">' if live else '<meta name="robots" content="noindex,nofollow">'
(out/'works.html').write_text(f"""<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>制作実績 Works｜合同会社Wegbahn</title>{seo}<link rel="stylesheet" href="/style.css"></head><body><main class="wrap"><a class="workback" href="/">← Wegbahn</a><h1 style="font:normal clamp(3rem,9vw,7rem)/1 Georgia;margin:3rem 0 1rem">Works</h1>制作実績<div class="portfolio">{cards}<a class="workback" href="/contact">制作について相談する →</a></main></body></html>""")
