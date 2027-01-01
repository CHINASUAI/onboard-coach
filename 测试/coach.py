from pathlib import Path
from playwright.sync_api import sync_playwright
import os, unittest
ROOT = Path(__file__).resolve().parents[1]
URL = (ROOT/'pro.mira/ui/coach.html').as_uri()

class Coach(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pw = sync_playwright().start()
        edge = Path(os.getenv('ProgramFiles(x86)', ''))/'Microsoft/Edge/Application/msedge.exe'
        cls.browser = cls.pw.chromium.launch(executable_path=str(edge) if edge.exists() else None)
    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()
    def setUp(self):
        self.p = p = self.browser.new_page(viewport={'width':320,'height':740})
        self.errors = []
        p.on('pageerror', lambda e: self.errors.append(str(e)))
        p.set_default_timeout(1600)
        p.add_init_script("""window.calls=[];window.connected=true;
        window.space={session:{bound:()=>connected,send:(...args)=>{calls.push(args);return window.reply?.()}}};
        Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>{window.copied=t}}})""")
        p.goto(URL)
        self.l=p.locator
        self.click=p.click
        self.ev=p.evaluate
        self.q=self.l('#q')
    def tearDown(self):
        self.p.close()
        self.assertEqual([],self.errors)
    def start(self,i=1):
        self.click('#choices button:nth-child(%s)'%i)
    def test_first_use_unbound(self):
        self.ev("connected=false;document.dispatchEvent(new Event('visibilitychange'))")
        self.assertIn('第一次',self.l('#home').inner_text())
        self.assertIn('工作会话',self.l('#home').inner_text())
        self.start()
        self.assertFalse(self.l('#sendArea').is_visible())
        self.assertIn('粘贴',self.l('#askSteps').inner_text())
        self.assertIn('回复',self.l('#askSteps').inner_text())
        self.assertEqual(self.ev('calls'),[])

    def test_recopy_after_edit(self):
        self.start()
        self.q.fill('我要给店员写排班通知')
        self.assertNotEqual(self.ev('copied'),self.q.input_value())
        self.assertIn('重新复制',self.l('#askNote').inner_text())
        self.click('#copyDraft')
        self.assertEqual(self.ev('copied'),self.q.input_value())
        self.assertEqual(self.ev('calls'),[])
        self.click('#askBtn')
        self.assertEqual(self.ev('calls'),[['ask',self.q.input_value()]])

    def test_late_copy_after_send(self):
        self.ev('navigator.clipboard.writeText=()=>new Promise(r=>window.completeCopy=r);void 0')
        self.start()
        self.click('#askBtn')
        self.ev('completeCopy()')
        self.assertIn('已提交',self.l('#askNote').inner_text())
        self.assertTrue(self.l('#askBtn').is_disabled())

    def test_pending_undo(self):
        self.start()
        self.q.fill('我的草稿')
        self.click('#more summary')
        self.l('#examples button').last.click()
        self.click('#applyDraft')
        self.ev("window.reply=()=>new Promise(r=>window.done=r);void 0")
        self.click('#askBtn')
        self.ev("undoDraft.click()")
        self.assertEqual(self.q.input_value(),self.ev('calls[0][1]'))
        self.ev('done({ok:true})')
        self.assertIn('已提交',self.l('#askNote').inner_text())

    def test_resume_exercise(self):
        self.start(5)
        self.click('#toAsk')
        self.click('#backHome')
        self.click('#resume')
        self.click('#returnPage')
        self.assertTrue(self.l('#symptom').is_visible())

    def test_first_use_bound(self):
        self.assertIn('我是新手',self.l('#firstSteps').inner_text())
        self.start()
        self.assertIn('选一种',self.l('#askSteps').inner_text())
        self.assertEqual(self.ev('calls'),[])
        self.click('#backHome')
        self.assertFalse(self.l('#firstSteps').is_visible())
        self.click('#helpBtn')
        self.assertIn('第一次',self.l('#guide').inner_text())

    def test_late_denial_after_send(self):
        self.ev('navigator.clipboard.writeText=()=>new Promise((_,r)=>window.failCopy=r);void 0')
        self.start()
        self.click('#askBtn')
        self.ev('failCopy()')
        self.assertIn('已提交',self.l('#askNote').inner_text())
        self.assertEqual(len(self.ev('calls')),1)

    def test_draft(self):
        self.start()
        self.assertIn('我是 Mira 新手', self.q.input_value())
        self.q.fill('原来的业务')
        self.click('#more summary')
        self.l('#examples button').last.click()
        self.assertEqual(self.q.input_value(),'原来的业务')
        self.click('#applyDraft')
        self.assertNotEqual(self.q.input_value(),'原来的业务')
        self.click('#undoDraft')
        self.assertEqual(self.q.input_value(),'原来的业务')
        self.assertEqual(self.ev('calls'),[])
    def test_practice(self):
        self.start()
        self.p.get_by_role('button',name='三天练习',exact=True).click()
        self.click('#pathBtn')
        self.assertEqual(self.ev('calls'),[])
        self.assertIn('三天', self.q.input_value())
    def test_no_duplicate(self):
        self.start(5)
        self.p.get_by_role("button",name="员工体检",exact=True).click()
        self.click('#sampleAudit')
        self.click('#sampleAudit')
        self.assertEqual(2,len(self.l('#roster').input_value().splitlines()))
    def test_limit(self):
        self.start()
        self.q.fill('字'*4001)
        self.click('#askBtn')
        self.assertEqual(self.ev('calls'),[])
        self.assertIn('4000',self.l('#askNote').inner_text())

    def test_copy_and_no_session(self):
        self.ev('connected=false')
        self.start()
        self.assertEqual(self.ev('copied'),self.q.input_value())
        self.assertFalse(self.l('#sendArea').is_visible())
        self.ev("navigator.clipboard.writeText=async()=>{throw Error()};document.execCommand=()=>false")
        self.click('#copyDraft')
        self.assertIn('全选',self.l('#askNote').inner_text())
        self.assertEqual(self.ev('q.selectionEnd'),len(self.q.input_value()))
        self.assertEqual(self.ev('calls'),[])
    def test_denied(self):
        self.start()
        for code in ['not_granted','no_session','not_open_to_you','needs_gesture']:
            self.ev("c=>window.reply=()=>Promise.reject({code:c})",code)
            self.click('#askBtn')
            self.assertIn('草稿还在',self.l('#askNote').inner_text())
        self.assertIn('我是 Mira 新手',self.q.input_value())
    def test_receipt_lock(self):
        self.start()
        self.ev('window.reply=()=>new Promise(r=>window.done=r);void 0')
        self.click('#askBtn')
        self.ev("askBtn.click()")
        self.assertTrue(self.l('#askBtn').is_disabled())
        self.ev("done({ok:true})")
        self.assertIn('已提交',self.l('#askNote').inner_text())
        self.assertTrue(self.l('#askBtn').is_disabled())
        self.assertEqual(len(self.ev('calls')),1)
        self.click('#recheck')
        self.assertTrue(self.l('#askBtn').is_enabled())
    def test_timeout(self):
        self.start()
        self.ev("""window.orig=window.setTimeout;window.setTimeout=(fn,t)=>orig(fn,t===12000?10:t);
        window.reply=()=>new Promise(r=>window.finish=r);void 0""")
        self.click('#askBtn')
        self.l('#recheck').wait_for()
        self.ev("finish({ok:true})")
        self.assertIn('回执',self.l('#askNote').inner_text())
        self.assertEqual(len(self.ev('calls')),1)
    def test_search(self):
        self.start(5)
        self.l('#symptom').fill('卡住')
        self.assertGreater(self.l('#topics details:visible').count(),0)
        self.l('#symptom').fill('独特问题xyz')
        self.assertEqual(self.l('#topics details:visible').count(),0)
        self.click('#askSearch')
        self.assertIn('独特问题xyz',self.q.input_value())
        self.click('#returnPage')
        self.click('#clearSearch')
        self.assertEqual(self.l('#topics details:visible').count(),30)
        self.l('#topics summary').first.click()
        self.l('#topics button').first.click()
        self.assertTrue(self.q.is_visible())
        self.assertEqual(self.ev('calls'),[])
    def test_delivery_brief_respects_existing_draft(self):
        self.click('#quickAsk')
        self.q.fill('这份草稿要保留')
        self.click('#backHome')
        self.click('#deliveryHome')
        self.click('#deliveryDraft')
        self.assertTrue(self.l('#delivery').is_visible())
        self.l('#deliveryTask').fill('做一条新手教程')
        self.click('#deliveryDraft')
        self.assertEqual(self.q.input_value(),'这份草稿要保留')
        self.assertIn('做一条新手教程',self.l('#incoming').inner_text())
        self.assertIn('等我确认后再开工',self.l('#incoming').inner_text())
        self.click('#keepDraft')
        self.click('#returnPage')
        self.assertEqual(self.l('#deliveryTask').input_value(),'做一条新手教程')
        self.assertEqual(self.ev('calls'),[])

    def test_delivery_review_requires_both_decisions(self):
        self.click('#deliveryHome')
        self.assertTrue(self.ev('document.documentElement.scrollWidth <= innerWidth'))
        self.assertTrue(self.l('#deliveryReport').is_disabled())
        self.l('#deliveryOne').select_option('通过')
        self.assertTrue(self.l('#deliveryReport').is_disabled())
        self.assertEqual(self.l('#deliveryTwo option[value="通过"]').count(),0)
        self.l('#deliveryTwo').select_option('待补')
        self.click('#deliveryReport')
        self.assertIn('教程.mp4 00:34',self.q.input_value())
        self.assertIn('展示去哪打开成果：待补',self.q.input_value())
        self.assertEqual(self.ev('calls'),[])
        self.click('#returnPage')
        self.assertEqual(self.l('#deliveryTwo').input_value(),'待补')

    def test_roundtable_practice(self):
        self.start(5)
        self.l('#symptom').fill('圆桌')
        cards = self.l('#topics details:visible')
        self.assertEqual(cards.count(), 4)
        for card in cards.all():
            card.locator('summary').click()
            self.assertIn('验收', card.locator('.done').inner_text())
            self.assertEqual(card.locator('a').get_attribute('href'),
                             'https://mirasim.ai/@pjnfm3ps/roundtable-01')
        cards.first.locator('button').click()
        self.assertIn('并行派活', self.q.input_value())
        self.assertEqual(self.ev('calls'), [])

    def test_roles(self):
        self.start(3)
        self.click('#demo')
        self.click('#qa')
        self.click('#design')
        self.l('#staffName').fill('春风编辑')
        for key in ('brief','bundle','agentText'):
            self.assertIn('春风编辑',self.l('#'+key).input_value())
        self.click('#auditTeam')
        self.assertIn('春风编辑',self.l('#roster').input_value())
        self.click('#diagnose')
        self.assertTrue(self.l('#auditOut').is_visible())
        self.p.get_by_role('button',name='组织与配置',exact=True).click()
        self.click('#tryRole')
        self.assertIn('春风编辑',self.l('#order').input_value())
        self.click('#followPlan')
        self.assertIn('春风编辑',self.l('#wfSteps').input_value())
        self.assertIn('独立复核',self.l('#wfReview').input_value())
    def test_industries(self):
        for i in range(7):
            self.start(2)
            self.l('#industryPick').select_option(index=i)
            for j in range(3):
                self.l('#caseRole').select_option(index=j)
                self.assertIn(self.l('#caseAgent').input_value(),self.l('#casePack').input_value())
            goal=self.l('#caseGoal').inner_text()
            self.click('#caseRun')
            if i:
                self.l('.guard button').first.click()
                self.assertFalse(self.l('#flow').is_visible())
                self.click('#caseRun')
                self.l('.guard button').last.click()
            self.assertIn(goal,self.l('#wfCopy').input_value())
            self.assertEqual(self.l('#wfMap li').count(),3)
            self.click('#backHome')
        self.assertEqual(self.ev('calls'),[])
    def test_flow(self):
        self.start(4)
        self.click('#wfDemo')
        self.click('#wfStart')
        self.l('#wfActions button').first.click()
        self.assertIn('填写',self.l('#wfError').inner_text())
        def act(label, proof):
            self.l('#wfProof').fill(proof)
            self.p.get_by_role('button',name=label,exact=True).click()
        act('记录卡点','缺资料')
        act('从原步骤恢复','资料已齐')
        for x in ['v1','v2']:
            act('记录接单','收到')
            act('提交审核',x)
            act('退回原岗','缺核对')
        self.assertIn('待本人裁决',self.l('#wfNow').inner_text())
        self.click('#wfDemo')
        self.l('.guard button').first.click()
        self.assertIn('v2',self.l('#wfCopy').input_value())
        self.l('#wfGoal').fill('新的练习')
        self.assertIn('v2',self.l('#lastLog').input_value())
    def test_switch(self):
        self.start(2)
        self.p.get_by_role('button', name='首单练习',exact=True).click()
        self.l('#deliver').fill('保留我的交付要求')
        self.l('#biz').select_option(index=1)
        self.l('.guard button').first.click()
        self.assertEqual(self.l('#deliver').input_value(),'保留我的交付要求')
        self.l('#biz').select_option(index=2)
        self.l('.guard button').last.click()
        self.assertNotEqual(self.l('#deliver').input_value(),'保留我的交付要求')
    def test_layout(self):
        self.l('#helpBtn').press('Enter')
        self.assertTrue(self.l('#guide').is_visible())
        self.p.keyboard.press('Escape')
        self.assertFalse(self.l('#guide').is_visible())
        for scheme,width in [('light',320),('dark',280)]:
            self.p.emulate_media(color_scheme=scheme)
            self.p.set_viewport_size({'width':width,'height':740})
            for i in range(1,6):
                self.start(i)
                for j in range(self.l('#tabs button').count()):
                    self.l('#tabs button').nth(j).click()
                    self.assertLessEqual(self.ev('document.documentElement.scrollWidth'),width)
                self.click('#backHome')
    def test_starter(self):
        self.ev("""window.kv={'coach.arm':{nonce:'one',until:Date.now()+30000}};
        space.storage={get:async k=>kv[k],set:async(k,v)=>{kv[k]=v;kv['coach.opened']=v}};
        document.dispatchEvent(new Event('visibilitychange'))""")
        self.start()
        self.assertEqual(self.ev("kv['coach.go']"),'one')
        self.assertEqual(self.ev("calls"),[])
        self.assertIn(self.q.input_value(),(ROOT/'helper/once.mjs').read_text('utf8'))
        self.p.wait_for_function("askNote.textContent.includes('已回应')",timeout=2000)
        self.click('#backHome')
        self.q.evaluate("(q)=>q.value='本地私有草稿'")
        self.ev("kv['coach.go']=null")
        self.start()
        self.assertIsNone(self.ev("kv['coach.go']"))
        self.assertEqual(self.q.input_value(),'本地私有草稿')
        self.click('#backHome')
        self.click('#openFresh')
        self.assertEqual(self.ev("kv['coach.go']"),'one')
        self.assertEqual(self.q.input_value(),'本地私有草稿')

if __name__ == '__main__':
    unittest.main(verbosity=2)
