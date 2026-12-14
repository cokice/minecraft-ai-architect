from pathlib import Path
import subprocess,sys,fitz
from playwright.sync_api import sync_playwright
from build import root,out,cache,build
build(False)
pdf=root/'output/pdf/汐光庄园户型图与使用手册.pdf'
pdf.parent.mkdir(exist_ok=True,parents=True)
errors=[]
url=(out/'index.html').as_uri()
with sync_playwright() as p:
    b=p.chromium.launch()
    page=b.new_page(viewport={'width':1414,'height':1000},device_scale_factor=1)
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url+'?print')
    print(errors,flush=True)
    page.evaluate('document.fonts.ready')
    assert page.locator('.sheet').count()==9
    print(page.evaluate("""() => Array.from(document.querySelectorAll('.sheet')).map(el=>[el.id,el.scrollHeight,Math.round(el.querySelector('footer').getBoundingClientRect().bottom-el.getBoundingClientRect().top),...Array.from(el.querySelectorAll('.desk')).map(d=>[d.scrollHeight,d.clientHeight])])"""))
    if '--web' not in sys.argv:
        page.pdf(path=pdf,prefer_css_page_size=True,print_background=True)
        doc=fitz.open(pdf)
        assert len(doc)==9,len(doc)
        print('pdf pages',len(doc),[len(p.get_text()) for p in doc],pdf.stat().st_size)
        doc.close()
        subprocess.run(['pdftoppm','-scale-to','860','-png',str(pdf),str(cache/'review')],check=True)
    if '--export' in sys.argv:
        page.close()
        page=b.new_page(viewport={'width':1414,'height':1000},device_scale_factor=2)
        page.goto(url+'?print')
        page.evaluate('document.fonts.ready')
        for i,file in enumerate(['全岛总览','小屋与阁楼','主楼一层','主楼二层','灯塔','西岸','南庭','栖潮桥','设备图解']):
            page.locator('#sheet'+str(i)).screenshot(path=out/(str(i+1).zfill(2)+'_'+file+'.png'))
    page.close()
    for width,h in [(1350,930),(390,844),(768,970),(320,725)]:
        q=b.new_page(viewport={'width':width,'height':h})
        q.on('pageerror',lambda e:errors.append(str(e)))
        q.goto(url)
        assert not errors,errors
        if width in [1350,390]:q.screenshot(path=cache/f'web{width}.png',full_page=True)
        for i in range(9):
            q.locator('nav [data-page="%d"]'%i).click()
            assert q.evaluate("document.body.scrollWidth<=innerWidth"),(width,i)
            if width in [1350,390] and i==2:q.screenshot(path=cache/f'map{width}.png',full_page=True)
        if width in (390,1350):
            q.locator('nav [data-page="0"]').click()
            q.locator('main .hot[data-page="2"]').first.click()
            q.locator('main .hot[data-room="11"]').click()
            q.locator('#route').click()
            assert '熔炼与锻造' in q.locator('main .map').inner_text()
            q.locator('#route').click()
            q.locator('main [data-zoom]').click()
            assert q.locator('dialog').is_visible()
            q.locator('#zoommap .hot[data-room="10"]').click()
            assert '材料仓库' in q.locator('.detail').inner_text()
            q.locator('#copy').click()
            q.wait_for_function("document.querySelector('#feedback').innerText.includes('已复制')",timeout=3200)
            print('clipboard',q.locator('#feedback').inner_text())
            q.locator('#find').select_option('28')
            assert '林地出口' in q.locator('main').inner_text()
            q.locator('button[data-xyz="-637 74 322"]').click()
            q.wait_for_function("document.querySelector('#feedback').innerText.includes('已复制　-637 74 322')",timeout=3200)
            q.locator('main [data-room="23"]').click()
            assert '西岸栈道' in q.locator('.detail').inner_text()
            for code in range(1,28):
                q.locator('#find').select_option(str(code).zfill(2))
                q.locator('main .hot[data-room="%02d"]'%code).click(timeout=2000)
                q.locator('#route').click()
                assert '俯视投影' in q.locator('main .map').inner_text()
        print('web',width,'OK',flush=True)
        q.close()
    b.close()
assert not errors,errors
