"""Optional browser smoke test: pip install playwright; playwright install chromium."""
import os, subprocess,sys,time,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
def main():
    with tempfile.TemporaryDirectory() as folder:
        env={**os.environ,'SUA_DATABASE':str(Path(folder)/'browser.sqlite3'),'OMP_NUM_THREADS':'2','MKL_NUM_THREADS':'2','HF_HUB_DISABLE_XET':'1'}
        server=subprocess.Popen([sys.executable,'-m','uvicorn','app.discussion_app:app','--host','127.0.0.1','--port','8765'],cwd=ROOT,env=env)
        try:
            with sync_playwright() as p:
                exe=os.environ.get('CHROMIUM_PATH')
                b=p.chromium.launch(headless=True,executable_path=exe,args=['--no-sandbox'])
                page=b.new_page(viewport={'width':1440,'height':1000},device_scale_factor=1)
                errors=[];page.on('response',lambda r:errors.append(r.url) if r.status>=400 and '/api/' in r.url else None);page.on('pageerror',lambda e:errors.append(str(e)))
                for i in range(30):
                    try:page.goto('http://127.0.0.1:8765',timeout=3000);break
                    except Exception:time.sleep(1)
                page.wait_for_selector('.portal-hero',timeout=60000)
                assert page.locator('.stat').count()==4
                page.screenshot(path=str(ROOT/'docs/screenshots/dashboard.png'),full_page=True)
                page.locator('[data-page=courses]').click();page.wait_for_selector('.course-card')
                assert page.locator('.course-card').count()==6
                page.screenshot(path=str(ROOT/'docs/screenshots/courses.png'),full_page=True)
                page.locator('[data-sis=course-open]').first.click()
                assert 'Natural Language Processing' in page.locator('main').inner_text()
                page.locator('[data-page=grades]').click();page.wait_for_selector('#grade-form')
                assert page.locator('.grade-table tbody tr').count()==6
                page.locator('#grade-midterm').fill('10')
                page.locator('#grade-project').fill('25')
                page.locator('#grade-final').fill('35')
                page.locator('#grade-assignments').fill('9')
                page.locator('#grade-quizzes').fill('8')
                page.locator('#grade-form button[type=submit]').click()
                page.wait_for_function("document.querySelector('.grade-table tbody tr').innerText.includes('87')")
                page.evaluate('window.scrollTo(0,0)');page.wait_for_timeout(3300)
                page.screenshot(path=str(ROOT/'docs/screenshots/grades.png'),full_page=True)
                with page.expect_download() as gd:page.locator('[data-sis=grade-export]').click()
                assert gd.value.suggested_filename.endswith('.csv')
                page.locator('[data-page=planner]').click()
                from datetime import date,timedelta
                page.locator('#planner-title').fill('My overlapping revision')
                page.locator('#planner-course').select_option('AIE241')
                page.locator('#planner-date').fill((date.today()+timedelta(days=2)).isoformat())
                page.locator('#planner-time').fill('10:20');page.locator('#planner-end').fill('10:40')
                page.locator('#planner-form button[type=submit]').click()
                page.wait_for_function("Array.from(document.querySelectorAll('.task-main strong')).some(x=>x.innerText==='My overlapping revision')")
                page.evaluate('window.scrollTo(0,0)');page.wait_for_timeout(3300)
                page.screenshot(path=str(ROOT/'docs/screenshots/planner.png'),full_page=True)
                page.locator('[data-page=conflicts]').click();page.wait_for_selector('.conflict-hero')
                assert 'My overlapping revision' in page.locator('.alert-grid').inner_text()
                page.screenshot(path=str(ROOT/'docs/screenshots/conflicts.png'),full_page=True)
                page.locator('[data-sis=ack-alert]').first.click();page.wait_for_timeout(500)
                page.locator('[data-sis=conflict-status][data-value=reviewed]').click()
                assert page.locator('.sis-alert.acknowledged').count()>=1
                page.locator('[data-page=archive]').click();page.wait_for_selector('.ann-card')
                catalog=page.locator('#course-filter').inner_text()
                for name in ('Natural Language Processing','Data Mining','Computer Network','Operating System','Web Programming','Image Processing'):assert name in catalog,name
                page.locator('#course-filter').select_option('AIE323');page.wait_for_selector('#archive-results .ann-card');assert 'Data Mining' in page.locator('#archive-results').inner_text()
                page.locator('#course-filter').select_option('');page.wait_for_selector('#archive-results .ann-card')
                page.screenshot(path=str(ROOT/'docs/screenshots/archive.png'),full_page=True)
                page.locator('#search-query').fill('AIE241');page.locator('[data-act=search]').click();page.wait_for_selector('#archive-results .ann-card');assert 'AIE241' in page.locator('#archive-results').inner_text()
                page.locator('#search-query').fill('midterm examination assessment');page.locator('[data-mode=semantic]').click();page.wait_for_selector('#archive-results .ann-card',timeout=60000)
                page.locator('[data-page=analyze]').click();page.locator('[data-act=sample]').click();page.locator('#predict-label').select_option('Exam');page.locator('[data-act=run-analysis]').click();page.wait_for_selector('[data-act=save]',timeout=60000)
                page.wait_for_selector('.source-tags mark',timeout=25000)
                assert 'Live NLP trace' in page.locator('main').inner_text()
                page.screenshot(path=str(ROOT/'docs/screenshots/analysis.png'),full_page=True)
                page.locator('[data-detail=preview]').first.click();page.locator('[data-tab=preprocess]').click();assert 'POS source' in page.locator('#drawer-panel').inner_text();page.locator('[data-act=close]').click()
                page.locator('[data-act=save]').click();page.wait_for_selector('#archive-results .ann-card',timeout=60000)
                page.locator('[data-page=schedule]').click();page.wait_for_selector('.calendar-grid')
                page.screenshot(path=str(ROOT/'docs/screenshots/schedule.png'),full_page=True)
                with page.expect_download() as dl:page.locator('[data-act=export]').click()
                assert dl.value.suggested_filename.endswith('.ics')
                page.locator('[data-page=evaluation]').click();page.wait_for_selector('.metric-table',timeout=60000)
                page.wait_for_selector('.matrix td')
                assert page.locator('.matrix td').count()==36
                page.screenshot(path=str(ROOT/'docs/screenshots/evaluation.png'),full_page=True)
                mobile=b.new_page(viewport={'width':390,'height':844},device_scale_factor=1,is_mobile=True,has_touch=True)
                mobile.goto('http://127.0.0.1:8765');mobile.wait_for_selector('.portal-hero');mobile.screenshot(path=str(ROOT/'docs/screenshots/mobile.png'),full_page=True)
                assert not errors,errors
                b.close()
                print('PASS: dashboard, courses, persistent grades and CSV, planner, exact conflicts and review, archive, keyword and semantic search, analyze, preview, save, schedule, export, evaluation and responsive mobile rendering.')
        finally:server.terminate();server.wait(timeout=20)
if __name__=='__main__':main()
