"""Explicit opt-in for one unsent Mira desktop draft. No model call."""
from pathlib import Path
import subprocess, json, sys
from playwright.sync_api import sync_playwright
if sys.argv[1:] not in (['--open-one-draft'],['--open-one-draft','--installed']):
    sys.exit('此检查会打开一个新的工作会话，填入固定草稿。请显式加 --open-one-draft。')
cli=Path.home()/'.mirasim/bin/mirasim.exe'
root=Path(__file__).resolve().parents[1]
def call(*args):
    return json.loads(subprocess.check_output([cli,'ui-cli',*args],encoding='utf8',timeout=10))
def atom(name, **options):
    reply={'contribOpen':'contribOpened','spaceAppCall':'spaceAppResult'}[name]
    r=next(f for f in call('call',name,'--args',json.dumps(options))['frames'] if f['type']==reply)
    assert r['ok'],name
    return r
installed='--installed' in sys.argv
entry='onboard-coach-030@dev'
if installed:
    from installed import verify
    entry,root=verify()
page=atom('contribOpen',contribution=entry+'/app/coach',place='app')
assert 'openFresh' in page['html']
print('Mira 页面',page['hash'])
def storage(args):
    op,key,*value=args
    assert op in ('get','set') and key in ('coach.arm','coach.go','coach.opened')
    payload={'key':key}
    if op=='set':
        assert key=='coach.go' and len(value[0])==36
        payload['value']=value[0]
    result=atom('spaceAppCall',id='plugin:'+entry,session='coach-once',action='storage.'+op,args=payload)
    return result['data'].get('value')
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='msedge')
    tab=browser.new_page(viewport={'width':360,'height':780})
    tab.expose_function('storeAction',storage)
    tab.evaluate("""window.space={storage:{get:k=>storeAction(['get',k]),set:(k,v)=>storeAction(['set',k,v])}}""")
    helper=subprocess.Popen(['node',root/'helper/once.mjs','--arm' if installed else '--dev'])
    tab.set_content(page['html'])
    first=tab.locator('#choices button').first
    tab.wait_for_function("document.querySelector('#choices small')?.textContent.includes('新会话')",timeout=16000)
    first.click()
    text=tab.locator('#q').input_value()
    tab.wait_for_function("askNote.textContent.includes('已回应')",timeout=17000)
    assert helper.wait(10)==0
    print('页面点击、宿主存储、一次性助手以及打开回执均已核实。')
    browser.close()
    for selector in ('[data-composer=input]:focus','[data-tile-key]:not(:has([data-turn-session])) [data-composer=input]'):
        try:
            result=call('read','--selector',selector)
        except subprocess.CalledProcessError:
            continue
        if result['matched']==1 and result['text']==text:
            print('桌面唯一目标输入框逐字一致',len(text))
            break
    else:
        sys.exit('收到打开回执，未确认唯一的桌面输入框。')
