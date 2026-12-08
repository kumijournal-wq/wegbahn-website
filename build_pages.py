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
files += [
    'inhouse/index.html', 'inhouse/style.css', 'inhouse/main.js', 'inhouse/inquiry.js',
    'inhouse/assets/coaching.webp', 'inhouse/assets/interview.webp', 'inhouse/assets/review.webp',
    'inhouse/assets/wegbahn-logo.png', 'inhouse/assets/inhouse.woff2', 'inhouse/assets/inhouse-OFL.txt',
]
import json,re
from html import escape as esc
groups={'':('/works','すべて'),'system':('/works-system','システム・アプリ開発'),'automation':('/works-automation','業務改善・AI導入支援'),'creative':('/works-creative','SNS運用・集客支援'),'research':('/ai-research','AI研究')}
data=json.loads((src/'works.json').read_text())
items=data['items']
assert all(re.fullmatch('[a-z0-9-]+',w['slug']) and w['group'] in groups and w['group'] for w in items)
routes=[v[0] for v in groups.values()]+['/projects/'+w['slug'] for w in items]
assert len(routes)==len(set(routes))
allowed=set(files+[r[1:]+'.html' for r in routes]+['404.html','_headers','robots.txt']+(['sitemap.xml'] if live else []))
if out.is_symlink() or any(p.is_symlink() or (p.is_file() and p.relative_to(out).as_posix() not in allowed) for p in out.rglob('*')):
    raise ValueError('Use a clean pages-out directory')
for f in files:
    (out/f).parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(src/f,out/f)
inhouse = out/'inhouse/index.html'
inhouse_meta = ('<link rel="canonical" href="https://wegbahn.com/inhouse/">' if live
                else '<meta name="robots" content="noindex,nofollow">')
inhouse.write_text(inhouse.read_text().replace('</head>', inhouse_meta + '</head>'))
home=out/'index.html'
s=home.read_text()
old=s.split('property="og:image" content="',1)[1].split('"',1)[0]
if s.count(old)!=1:
    raise ValueError('Review og:image source')
meta='<meta property="og:type" content="website">'
if live:
    meta+='<link rel="canonical" href="https://wegbahn.com/"><meta property="og:url" content="https://wegbahn.com/">'
else:
    meta+='<meta name="robots" content="noindex,nofollow">'
home.write_text(s.replace(old,origin+'/assets/wood.webp').replace('</head>',meta+'\n</head>'))
(out/'robots.txt').write_text('User-agent: *\nAllow: /\n'+('Sitemap: https://wegbahn.com/sitemap.xml\n' if live else ''))
(out/'_headers').write_text('/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n'+('' if live else '  X-Robots-Tag: noindex, nofollow\n'))
(out/'404.html').write_text('''<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>ページが見つかりません｜Wegbahn</title><style>body{background:#111;color:white;margin:12vh 8vw;font:1rem/2 sans-serif}h1{font-size:clamp(1.4rem,4vw,3rem)}a{color:inherit}</style><main>Wegbahn　/　404<h1>ページが見つかりません</h1><a href="/">トップページに戻る</a></main></html>''')
print('production' if live else 'preview',origin,len(allowed),'files')

# One source for the featured project, category indexes and detail pages.
def page(path,title,description,body):
    seo=(f'<link rel="canonical" href="{origin}{path}">' if live else '<meta name="robots" content="noindex,nofollow">')
    dest=out/(path[1:]+'.html')
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(f"""<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)}｜合同会社Wegbahn</title><meta name="description" content="{esc(description)}">{seo}<link rel="icon" href="/assets/icon.svg"><link rel="stylesheet" href="/style.css"></head><body><main class="wrap catalogue"><div class="crumb"><a href="/">← Wegbahn</a><a href="/contact">相談する →</a></div>{body}<div class="crumb"><a href="/works">制作実績一覧</a><a href="/contact">制作について相談する →</a></div></main></body></html>""")

def link(w):
    return '/projects/'+w['slug']

public_services={
    'site-signal': ('https://site-signal-127.onrender.com/', 'セキュリティ設定を診断する'),
    'woof': ('https://dogs.wegbahn.com/', 'お出かけマップを使う'),
}
assert set(public_services) <= {w['slug'] for w in items}

def service_link(w):
    service=public_services.get(w['slug'])
    if not service:
        return ''
    url,label=service
    return f'<a class="service-action" href="{esc(url)}">{esc(label)} ↗</a>'

def public_block():
    options=''.join(f'<li>{service_link({"slug": slug})}</li>' for slug in public_services)
    return f'<section class="public-tools" aria-labelledby="public-tools-title"><h2 id="public-tools-title">公開中のサービス</h2><p>実際に使えるWebサービスはこちらから。</p><ul>{options}</ul></section>'

def card(w):
    action=service_link(w)
    badge='<span class="service-badge">公開中</span>' if action else ''
    return f"""<article><a class="case-link" href="{link(w)}">{w['art']}<div><small>{esc(w['label'])}{badge}</small><h3>{esc(w['title'])}</h3><p>{esc(w['intro'])}</p><b>制作内容を見る →</b></div></a>{action}</article>"""

feature=next(w for w in items if w['slug']==data['featured'])
assert home.read_text().count('<!-- featured-work -->')==1
home.write_text(home.read_text().replace('<!-- featured-work -->',public_block()+'<div class="spot">'+card(feature)+'</div><div class="moreworks"><a href="/works">事業別に実績を見る →</a><a href="/ai-research">AI研究を見る →</a></div>'))
for key,(path,label) in groups.items():
    selected=[w for w in items if not key or w['group']==key]
    tabs=''
    for k,(url,name) in groups.items():
        current=' aria-current="page"' if k==key else ''
        count=sum(not k or w['group']==k for w in items)
        tabs+=f'<a href="{url}"{current}>{name} <span>{count}</span></a>'
    heading='AI Research' if key=='research' else 'Works'
    sub='制作実績' if not key else label
    desc={'':'事業別に、制作の背景と取り組みをご紹介します。','research':'AIに仕事を引き継ぐ方法や、人が使いやすい画面を試作しながら研究しています。','system':'使う人の動きに合わせて設計したサイトやアプリを紹介します。','automation':'日々の業務を見直し、手作業を減らす仕組みや使い方を伝える教材を作っています。','creative':'投稿の企画に役立つ分析から、映像編集や配信用の素材制作までをご紹介します。'}[key]
    published=public_block() if not key else ''
    page(path,sub,desc,f'<h1>{heading}</h1><h2>{sub}</h2><p>{desc}</p>{published}<div class="filters" role="navigation" aria-label="事業別の制作実績">{tabs}</div><div class="portfolio">'+''.join(card(w) for w in selected)+'</div>')
for w in items:
    path,label=groups[w['group']]
    titles=('研究の問い','試したこと','検証のポイント') if w['group']=='research' else ('背景と課題','制作したもの','使い方と工夫')
    story=''.join(f'<section><h2>{name}</h2><p>{esc(w[field])}</p></section>' for name,field in zip(titles,('challenge','approach','outcome')))
    action=service_link(w)
    if w['slug']=='site-signal':
        action+='<p class="service-note">ご自身が管理する公開サイトが対象です。公開情報による設定点検で、侵入テストや安全性の保証ではありません。</p>'
    extra='<p><a href="/#services">事業内容を見る →</a></p>' if w['slug']=='corporate' else ''
    page(link(w),w['title'],w['intro'],f"""<div class="storypage"><a href="{path}">← {label}</a><small>{esc(w['label'])}</small><h1>{esc(w['title'])}</h1><p>{esc(w['intro'])}</p>{action}{w['art']}{story}{extra}<p><a href="{path}">{label}の一覧へ →</a></p></div>""")
if live:
    (out/'sitemap.xml').write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{origin}{path}</loc></url>' for path in ['/', '/inhouse/']+routes)+'</urlset>\n')
