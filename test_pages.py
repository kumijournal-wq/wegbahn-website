from pathlib import Path
import os, subprocess, tempfile, threading, http.server, functools
from playwright.sync_api import sync_playwright
from xml.etree import ElementTree
root=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as tmp:
 for mode,branch,flag in [('live','main','1'),('preview','review','1'),('default','main','0')]:
  d=Path(tmp)/mode
  d.mkdir()
  (d/'dist').symlink_to(root/'dist',target_is_directory=True)
  subprocess.run(['python3',str(root/'build_pages.py')],cwd=d,check=True,env=dict(os.environ,CF_PAGES_URL='https://example.pages.dev',CF_PAGES_BRANCH=branch,WEGBAHN_LIVE=flag))
  out=d/'pages-out'
  live=mode=='live'
  s=(out/'index.html').read_text()
  assert ('noindex' in s)==(not live) and ('noindex' in (out/'_headers').read_text())==(not live)
  assert ('https://wegbahn.com/assets/' if live else 'https://example.pages.dev/assets/') in s
  assert (out/'sitemap.xml').exists()==live and ('canonical' in s)==live
  inhouse=(out/'inhouse/index.html').read_text()
  assert 'href="/inhouse/"' in s and ('noindex' in inhouse)==(not live)
  if live: assert 'https://wegbahn.com/inhouse/' in (out/'sitemap.xml').read_text()
  archive=(out/'works.html').read_text()
  assert archive.count('<article>')>=12 and 'AI研究' in archive and 'WegOne' in archive
  assert ('noindex' in archive)==(not live)
  assert not list(out.rglob('*.mp4'))
  assert not list(out.glob('assets/film-*'))
  for file in out.rglob('*.html'):
   html=file.read_text()
   assert '<video' not in html and '.mp4' not in html, file
  live_links=('https://site-signal-127.onrender.com/','https://dogs.wegbahn.com/')
  for link in live_links:
   assert link in archive and link in s
  assert live_links[0] in (out/'projects/site-signal.html').read_text()
  assert live_links[1] in (out/'projects/woof.html').read_text()
  assert 'class="service-action"' not in (out/'projects/wegone.html').read_text()
  assert '侵入テスト' in (out/'projects/site-signal.html').read_text()
  if live: ElementTree.parse(out/'sitemap.xml')
  assert 'noindex' in (out/'contact.html').read_text() and (out/'404.html').exists()
 class Quiet(http.server.SimpleHTTPRequestHandler):
  def log_message(self,*args): pass
 with http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(out))) as server,sync_playwright() as p:
  threading.Thread(target=server.serve_forever,daemon=True).start()
  browser_path=os.getenv('CHROMIUM_EXECUTABLE')
  b=p.chromium.launch(**({'executable_path':browser_path} if browser_path else {'channel':'chrome'}))
  errors=[]
  for w,h in [(320,568),(390,844),(768,1024),(1440,900)]:
   t=b.new_page(viewport=dict(width=w,height=h),reduced_motion='reduce')
   t.set_default_timeout(5500)
   t.on('pageerror',lambda e:errors.append(str(e)))
   t.on('response',lambda r:errors.append(r.url) if r.status>=400 else None)
   t.goto('http://127.0.0.1:%s/'%server.server_port)
   t.evaluate('document.fonts.ready')
   if os.getenv('SCREEN_DIR') and w in (390,1440): t.screenshot(path=str(Path(os.environ['SCREEN_DIR'])/f'{w}.png'))
   assert t.evaluate('document.documentElement.scrollWidth')==w
   assert t.locator('#works article:visible').count()==1
   t.click('#services a[href="/inhouse/"]')
   t.wait_for_load_state('load')
   t.evaluate('document.fonts.ready')
   assert '自社の力に。' in t.inner_text('h1')
   t.click('[data-plan="20"]')
   assert t.input_value('#plan')=='20', (w,t.url,errors)
   t.goto('http://127.0.0.1:%s/works.html'%server.server_port)
   assert t.locator('.portfolio article:visible').count()>=12
   assert t.evaluate('document.documentElement.scrollWidth')==w
   assert t.locator('a[href="/contact"]').count()>=1
   assert t.locator('.filters a').count()==5
   routes=t.locator('.filters a,.case-link').evaluate_all("els=>els.map(e=>e.getAttribute('href'))")
   for route in routes:
    t.goto('http://127.0.0.1:%s%s.html'%(server.server_port,route))
    assert t.evaluate('document.documentElement.scrollWidth')==w,route
    if route=='/ai-research':
     assert t.locator('.case-link').count()>=2 and 'WegOne' in t.inner_text('main')
    if route.startswith('/projects/'):
     assert t.locator('.storypage section').count()==3
     assert t.locator('video').count()==0
     control=t.locator('.storypage .service-action')
     if route in ('/projects/woof','/projects/site-signal'):
      assert control.is_visible()
      assert control.get_attribute('href') in live_links
     else:
      assert not control.count()
   t.goto('http://127.0.0.1:%s/'%server.server_port)
   t.click('text=Clay');assert 'clay' in t.locator('.art .on').get_attribute('src')
   t.click('text=Silk');t.click('text=Wood')
   if w<=800:t.click('#menu')
   t.click('nav a[href="#services"]')
   assert not t.locator('#services details').count()
   links=t.locator('#services a[href="contact.html"]')
   assert links.count()==3 and all(a.is_visible() for a in links.all())
   links.first.click()
   t.fill('#message','15分の相談')
   assert t.evaluate('document.documentElement.scrollWidth')==w
   t.fill('#person','テスト');t.fill('#email','test@example.org');t.select_option('#topic',index=1);t.check('[type=checkbox]');t.click('form button');assert '15' in t.input_value('#draft');t.click('#edit')
   t.close();print(w,'OK',flush=True)
  b.close();server.shutdown()
  assert not errors,errors
