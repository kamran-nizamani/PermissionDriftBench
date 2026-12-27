"""Optional browser smoke test. Synthetic choices live only in a temporary folder."""
from playwright.sync_api import sync_playwright
from pathlib import Path
from tempfile import TemporaryDirectory
from tri.review import read
from tri.reader import make
from shutil import which
with sync_playwright() as pw, TemporaryDirectory() as tmp:
    make(Path(tmp))
    chrome = which('google-chrome') or which('chromium')
    browser = pw.chromium.launch(executable_path=chrome, headless=True)
    for who,width in [('A',390),('B',350)]:
        page=browser.new_page(viewport={'width':width,'height':860},offline=True)
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda r:errors.append(r.url) if r.url.startswith('http') else None)
        page.goto((Path(tmp)/f'Reader_{who}.html').resolve().as_uri())
        assert not errors,errors
        page.click('#next')
        assert page.locator('#feedback').inner_text()
        assert page.locator('#download').is_disabled()
        for i in range(42):
            assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
            page.evaluate('''(i)=>{document.querySelectorAll("fieldset").forEach((f,k)=>f.querySelectorAll("input")[(i+k)%f.querySelectorAll("input").length].click())}''',i)
            if i==0:
                page.fill("#note",'=1+1')
            if i==1:
                page.click('#prev')
                assert page.locator('#note').input_value()=='=1+1'
                page.click('#next')
            page.locator('#next').evaluate('(x)=>x.click()')
        with page.expect_download(timeout=4000) as file:
            page.click('#download')
        dest=Path(tmp)/file.value.suggested_filename
        file.value.save_as(dest)
        assert len(read(who,dest))==42
        assert "'=1+1" in dest.read_text()
        assert not errors,errors
        print(who,"validated test-only offline round trip, 42 rows")
        page.close()
    browser.close()
