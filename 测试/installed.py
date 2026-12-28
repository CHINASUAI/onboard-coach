"""Read-only installed-package check for Mira Desktop on Windows. No model call."""
import json
import subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
CLI=Path.home()/'.mirasim/bin/mirasim.exe'
IDS={'onboard-coach@direct','chinasuai.onboard-coach@mira'}

def read(*args):
    return json.loads(subprocess.check_output([CLI,'ui-cli',*args],timeout=15,encoding='utf8'))

def content(path):
    return path.read_text(encoding='utf-8-sig')

def verify():
    version=json.loads(content(ROOT/'plugin.json'))['version']
    reply=read('call','contribGet')
    rows=next(r['rows'] for r in reply['frames'] if r['type']=='contributions')
    entries=[r for r in rows if r['kind']=='app' and r['state']=='ready'
             and r.get('plugin',{}).get('id') in IDS | {'onboard-coach-030@dev'}]
    if len(entries)!=1:
        raise RuntimeError('请检查是否有重复挂载或未启用的插件')
    entry=entries[0]
    plugin=entry['plugin']
    pid=plugin['id']
    if pid not in IDS or plugin['version']!=version or entry['key']!=pid+'/app/coach':
        raise RuntimeError('侧栏版本与待验包不一致')
    skills=[s for s in read('skill','list') if s.get('name')=='onboard-coach' and s.get('enabled')]
    if not skills or any(s.get('plugin')!=pid for s in skills):
        raise RuntimeError('技能来源与页面不一致')
    skill=Path('skills/onboard-coach')
    actual=(Path.home()/'.agents'/skill).resolve(strict=True)
    root=actual.parents[1]
    if actual!=(root/skill).resolve() or any(Path(s['path']).resolve()!=actual for s in skills):
        raise RuntimeError('技能目录未指向同一个包')
    files=[Path('plugin.json'),Path('pro.mira/ui/coach.html')]
    for directory in [skill,Path('helper')]:
        files.extend(p.relative_to(ROOT) for p in (ROOT/directory).rglob('*') if p.is_file())
    for f in files:
        if content(ROOT/f)!=content(root/f):
            raise RuntimeError('已装内容与待验包不同 '+str(f))
    reply=read('call','contribOpen','--args',json.dumps(dict(contribution=entry['key'],place='app')))
    page=next(r for r in reply['frames'] if r['type']=='contribOpened')
    if not page.get('ok') or page.get('pluginId')!=pid or 'openFresh' not in page.get('html',''):
        raise RuntimeError('宿主无法打开已安装的上手教练')
    print('已验证',pid,version,'文件数',len(files),'页面',page['hash'],'技能',actual)
    return pid,root

if __name__=='__main__':
    verify()
