from collect_photos import build,work,records,origin,out,digest,original,bundle
from playwright.sync_api import sync_playwright
file=build()
with sync_playwright() as p:
 b=p.chromium.launch()
 for width,h in [(1240,810),(390,844),(800,1050),(320,700)]:
  q=b.new_page(viewport={'width':width,'height':h})
  errors=[]
  q.on('pageerror',lambda err:errors.append(str(err)))
  q.goto(file.as_uri())
  assert not errors,errors
  q.evaluate('Promise.all(Array.from(document.images).filter(x=>x.src).map(x=>x.decode()))')
  q.screenshot(path=work/f'album{width}.png',full_page=True)
  assert q.evaluate('document.body.scrollWidth<=innerWidth')
  q.locator('#browse').click()
  assert q.locator('#gallery button').count()==24 and q.evaluate('document.body.scrollWidth<=innerWidth')
  q.locator('#gallery button').nth(21).click()
  assert q.locator('#title').inner_text()=='灯塔守夜'
  q.locator('#expand').click()
  q.evaluate("document.getElementById('big').decode()")
  assert q.locator('#big').evaluate('el=>el.naturalWidth')==3840
  q.keyboard.press('ArrowRight')
  assert q.locator('#num').inner_text()=='23'
  q.keyboard.press('Escape')
  q.locator('#play').click()
  assert q.locator('#play').get_attribute('aria-pressed')=='true'
  if width==390:q.wait_for_function("document.getElementById('num').innerText==='24'",timeout=6500)
  q.locator('#play').click()
  if width==1240:
   for i in range(24):
    q.evaluate(f'pick({i})')
    q.evaluate("document.getElementById('frame').decode()")
    assert q.locator('#frame').evaluate('el=>el.naturalWidth')==1440
    assert digest(out/'4K'/f'{i+1:02d}.png')==digest(original(records[i][0]))
  print(width,'OK',errors,flush=True)
  assert not errors
  q.close()
 b.close()
bundle()
