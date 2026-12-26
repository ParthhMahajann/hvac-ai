"""Chrome media acceptance with a synthetic microphone on a fresh database."""
import json
import os
from pathlib import Path
import sys
import tempfile
import threading
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
run_dir = Path(tempfile.mkdtemp(prefix='media-acceptance-', dir=ROOT / 'data'))
os.environ['HVAC_DB'] = str(run_dir / 'demo.db')
os.environ['HVAC_TEST'] = '1'

from app import main
from playwright.sync_api import sync_playwright
from werkzeug.serving import make_server

main.model_status = lambda: {'mode': 'fallback', 'model': None}
server = make_server('127.0.0.1', 0, main.app, threaded=True)
threading.Thread(target=server.serve_forever, daemon=True).start()
url = f'http://127.0.0.1:{server.server_port}'
external = []
errors = []


def local_only(route):
    if route.request.url.startswith(url + '/'):
        route.continue_()
    else:
        external.append(route.request.url)
        route.abort()


try:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',
            args=['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream',
                  f'--use-file-for-fake-audio-capture={ROOT / "web" / "voice-fixture.wav"}'],
        )
        context = browser.new_context(permissions=['microphone'])
        page = context.new_page()
        page.route('**/*', local_only)
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.goto(url)
        page.get_by_role('button', name='Start session', exact=True).press('Enter')
        page.get_by_role('heading', name='Operations overview').wait_for()

        def open_panel(key):
            page.locator('#nav details').evaluate_all('(groups) => groups.forEach(group => group.open=true)')
            page.locator(f'[data-page={key}]').click()

        open_panel('calls')
        page.get_by_role('heading', name='Voice console', exact=True).wait_for()
        page.locator('#micStart').click()
        try:
            page.get_by_text('Recording locally', exact=False).wait_for(timeout=12000)
        except Exception as exc:
            raise AssertionError(page.locator('#mediaStatus').text_content()) from exc
        page.wait_for_timeout(6500)
        started = time.perf_counter()
        page.locator('#micStop').click()
        page.wait_for_function("document.querySelector('#micText')?.value.toLowerCase().includes('not cooling')", timeout=150000)
        elapsed = time.perf_counter() - started
        transcript = page.locator('#micText').input_value()
        page.locator('#micSave').click()
        page.get_by_text('Saved transcript and repair intake', exact=False).wait_for()
        page.locator('#micCancel').click()
        page.get_by_text('Call ended.', exact=False).wait_for()
        voices = page.evaluate("speechSynthesis.getVoices().filter(v=>v.localService && v.lang.startsWith('en')).map(v=>v.name)")
        if voices:
            page.locator('#micSpeak').click()
            page.get_by_text('Playing installed local voice', exact=False).wait_for()
        print('Synthetic microphone and transcript capture passed:', transcript, flush=True)

        open_panel('equipment')
        page.get_by_role('heading', name='Equipment & warranty', exact=True).wait_for()
        page.locator('#ocrScan').click()
        try:
            page.get_by_text('staff verification required', exact=False).wait_for()
        except Exception as exc:
            raise AssertionError(page.locator('#mediaStatus').text_content()) from exc
        ocr = page.locator('#mediaStatus').text_content()
        assert 'CR-24X' in ocr
        page.locator('#search').fill('E0000')
        page.get_by_role('button', name='Search', exact=True).click()
        page.locator('tbody [data-id=E0000]').click()
        page.get_by_role('button', name='Verify serial', exact=True).click()
        page.locator('#serial').fill('FICT-ACCEPTANCE-VERIFIED')
        page.get_by_role('button', name='Save verified serial').click()
        page.get_by_text('FICT-ACCEPTANCE-VERIFIED', exact=True).first.wait_for()
        assert not external and not errors, (external, errors)
        evidence = {
            'microphone': 'Chrome synthetic device fed the local WAV fixture',
            'transcript': transcript, 'transcribe_wall_seconds': round(elapsed, 2),
            'local_english_voices': voices, 'ocr': ocr, 'serial_correction_saved': True,
            'browser_errors': errors, 'external_requests': external,
        }
        (run_dir / 'evidence.json').write_text(json.dumps(evidence, indent=2))
        print(json.dumps(evidence, indent=2))
        print('Acceptance evidence', run_dir / 'evidence.json')
        browser.close()
finally:
    server.shutdown()
