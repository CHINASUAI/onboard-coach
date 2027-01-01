import json
import os
import re
import tempfile
from pathlib import Path
import unittest

import coach

SOURCE = coach.ROOT / 'pro.mira/ui/coach.html'
CATALOG = re.compile(r'(<script type="application/json" id="roundtableData">)(.*?)(</script>)', re.S)

class Roundtable(coach.Coach):
    def check_width(self):
        self.assertTrue(self.ev('document.documentElement.scrollWidth <= innerWidth'))

    def test_home_and_episode_directory(self):
        self.assertTrue(self.ev("document.querySelector('#rtLatest').getBoundingClientRect().bottom < innerHeight"))
        self.click('#rtByIssue')
        self.assertEqual(self.l('#rtContent button').count(), 1)
        self.l('#rtContent button').first.click()
        self.assertEqual(self.l('#rtContent h4').count(), 7)
        self.assertEqual(self.l('#rtContent button').count(), 23)
        self.check_width()
        self.click('#rtBack')
        self.assertEqual(self.l('#rtContent button').count(), 1)
        self.click('#backHome')
        self.assertTrue(self.l('#rtLatest').is_visible())

    def test_filter_and_shared_details(self):
        self.click('#rtLatest')
        self.l('#rtContent').get_by_role('button', name='内存和 CPU 占用高怎么确认？').click()
        expected = self.l('#rtContent').inner_text()
        self.assertTrue(self.l('#rtContent a[href$="#t=5895"]').is_visible())
        self.click('#rtProblems')
        self.l('#rtCategory').select_option('常见故障')
        self.l('#rtQuery').fill('CPU')
        self.assertEqual(self.l('#rtContent button').count(), 1)
        self.l('#rtContent button').first.click()
        self.assertEqual(self.l('#rtContent').inner_text(), expected)
        self.check_width()
        self.click('#rtBack')
        self.assertEqual(self.l('#rtQuery').input_value(), 'CPU')
        self.assertEqual(self.l('#rtContent button').count(), 1)
        self.l('#rtQuery').fill('无内容匹配１２３')
        self.assertIn('没有找到', self.l('#rtContent').inner_text())

    def test_practice_copies_and_protects_existing_draft(self):
        self.click('#quickAsk')
        self.q.fill('这份手写草稿需要保留')
        self.click('#backHome')
        self.click('#rtLatest')
        self.l('#rtContent button').first.click()
        self.l('#rtContent').get_by_role('button', name='复制练习').click()
        prompt = self.l('#rtContent textarea').input_value()
        self.assertEqual(self.ev('copied'), prompt)
        self.l('#rtContent').get_by_role('button', name='填入练习草稿').click()
        self.assertEqual(self.q.input_value(), '这份手写草稿需要保留')
        self.assertEqual(self.l('#incoming').inner_text(), prompt)
        self.click('#applyDraft')
        self.assertEqual(self.q.input_value(), prompt)
        self.assertEqual(self.ev('calls'), [])
        self.click('#returnPage')
        self.assertIn('哪些事', self.l('#rtContent h3').inner_text())

    def test_both_talks(self):
        for i,(speaker,keyword,count,slides,start) in enumerate([
            ('Rick','多个AI助手',3,'mira-share-b',265),
            ('徐泉','AI原生出海',6,'xuquan-ai-org',2787)
        ]):
            entry = self.l('#topicList button').nth(i)
            self.assertIn(speaker,entry.inner_text())
            entry.press('Enter')
            self.assertIn(keyword,self.l('#rtContent h3').inner_text().replace(' ',''))
            self.assertEqual(self.l('#rtContent button').count(),count)
            self.assertEqual(self.l(f'#rtContent a[href$="{slides}"]').count(),1)
            self.assertEqual(self.l(f'#rtContent a[href$="#t={start}"]').count(),1)
            self.l('#rtContent button').first.click()
            self.assertIn(speaker,self.l('#rtContent').inner_text())
            self.click('#rtBack')
            self.assertEqual(self.l('#rtContent button').count(),count)
            self.click('#rtBack')
            self.assertEqual(self.l('#rtContent button').count(),23)
            self.assertEqual(self.l('#rtContent .speaker').count(),3)
            self.click('#rtProblems')
            for term in (speaker,keyword):
                self.l('#rtQuery').fill(term)
                # Rick's slides are also cited in the model settings reference.
                expected = count + (1 if term == 'Rick' else 0)
                self.assertEqual(self.l('#rtContent button').count(),expected)
            self.click('#backHome')
        self.assertEqual(self.ev('calls'),[])

    def test_rail_sizes(self):
        for width in (280,320,390,560,900):
            for mode in ('light','dark'):
                self.p.emulate_media(color_scheme=mode)
                self.p.set_viewport_size({'width':width,'height':680})
                self.p.reload()
                self.check_width()
                self.assertLess(self.ev("topicList.getBoundingClientRect().bottom"),500)
                self.assertEqual(self.ev("topicList.firstChild.offsetTop===topicList.lastChild.offsetTop"),width>=560)
                self.l('#topicList button').last.click()
                self.check_width()
                self.l('#rtContent button').first.click()
                self.check_width()
                self.click('#rtProblems')
                self.check_width()
                self.click('#backHome')
                self.click('#deliveryHome')
                self.check_width()

    def test_future_episode_data_only(self):
        text = SOURCE.read_text(encoding='utf-8')
        data = json.loads(CATALOG.search(text)[2])
        self.assertEqual(len(data), 1)
        original_url = 'https://cdn-assets.mirasim.ai/community/roundtable-01/full-1080p.mp4#t=265'
        fixture_url = 'https://example.test/roundtable-02/replay.mp4?quality=hd'
        fixture_href = fixture_url + '#t=265'
        item = {'id':'fixture', 'category':'新手入门', 'title':'跨期查找验证',
                'steps':['打开测试目录'], 'done':'可查见', 'note':'仅测试', 'time':[265,'00:04:25']}
        missing_time = dict(item, id='no-time', title='缺少时间的条目')
        del missing_time['time']
        data.append({'id':'02-test', 'title':'第二期 · 隔离测试资料', 'replayUrl':fixture_url,
                     'sections':[{'title':'测试章节','items':[item,missing_time]}]})
        data.append({'id':'03-test','title':'第三期 · 无视频地址',
                     'sections':[{'title':'测试章节','items':[dict(item,id='no-url',title='缺少地址的条目')]}]})
        def replay_href():
            return self.l('#rtContent').get_by_role('link', name='观看回放 00:04:25').get_attribute('href')
        with tempfile.TemporaryDirectory(prefix='coach-roundtable-') as directory:
            preview = Path(directory) / 'coach.html'
            preview.write_text(CATALOG.sub(lambda m: m[1]+json.dumps(data)+m[3],text),encoding='utf-8')
            self.p.goto(preview.as_uri())
            self.assertIn('第三期', self.l('#rtLatest').inner_text())
            self.click('#rtByIssue')
            self.assertEqual(self.l('#rtContent button').count(), 3)
            self.l('#rtContent').get_by_role('button',name='第二期 · 隔离测试资料').click()
            self.l('#rtContent').get_by_role('button', name='跨期查找验证').click()
            self.assertEqual(replay_href(), fixture_href)
            self.click('#rtBack')
            self.l('#rtContent').get_by_role('button', name='缺少时间的条目').click()
            self.assertEqual(self.l('#rtContent a').count(), 0)
            self.click('#rtProblems')
            self.l('#rtQuery').fill('跨期查找')
            self.assertIn('第二期',self.l('#rtContent button').first.inner_text())
            self.l('#rtContent button').first.click()
            self.assertEqual(replay_href(), fixture_href)
            self.click('#rtBack')
            self.l('#rtQuery').fill('缺少地址')
            self.l('#rtContent button').first.click()
            self.assertEqual(self.l('#rtContent a').count(), 0)
            self.click('#rtIssues')
            self.l('#rtContent').get_by_role('button',name='第一期圆桌会议',exact=False).click()
            self.l('#rtContent button').first.click()
            self.assertEqual(replay_href(), original_url)
            self.p.goto(coach.URL)

    @unittest.skipUnless(os.environ.get('COACH_SCREENSHOTS'), 'preview folder not requested')
    def test_preview_screenshots(self):
        out = Path(os.environ['COACH_SCREENSHOTS'])
        out.mkdir(parents=True, exist_ok=True)
        self.p.set_viewport_size({'width':350,'height':800})
        self.p.screenshot(path=out / '01-home.png',full_page=True)
        self.click('#rtLatest')
        self.p.screenshot(path=out / '02-episode.png',full_page=True)
        self.l('#rtContent button').first.click()
        self.p.screenshot(path=out / '03-lesson.png',full_page=True)
        self.click('#rtProblems')
        self.l('#rtCategory').select_option('项目管理')
        self.l('#rtQuery').fill('询盘')
        self.p.screenshot(path=out / '04-search.png',full_page=True)

if __name__ == '__main__':
    names = ['test_home_and_episode_directory','test_filter_and_shared_details',
             'test_practice_copies_and_protects_existing_draft','test_future_episode_data_only',
             'test_both_talks','test_rail_sizes','test_preview_screenshots']
    result = unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(Roundtable(n) for n in names))
    raise SystemExit(not result.wasSuccessful())
