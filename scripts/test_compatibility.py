"""Check published device data, per-app settings and conditional-pass filters."""
import unittest

import compatibility as c


class TestCompatibility(unittest.TestCase):
    def test_devices(self):
        self.assertEqual(set(c.ENV['devices']), set(c.DEVICES))
        for key, device in c.ENV['devices'].items():
            for field in ('model', 'api'):
                self.assertEqual(device[field], c.DATA['devices'][key][field])
            self.assertEqual(device['api'], {15: 35, 16: 36, 17: 37}[device['android']])

    def test_conditions(self):
        counts = {key: 0 for key in ('conditions', 'off', 'companion')}
        for app in c.DATA['apps']:
            groups = c.conditions(app)
            for group in groups:
                counts[group] += 1
            for key, state in c.latest(app).items():
                setup = c.setup_info(app, key)
                if state == 'COMPANION_PASS':
                    self.assertIn('companion', groups)
                if state in ('clone', 'configured', 'authorized', 'default'):
                    self.assertIsNotNone(setup, (app['package'], key))
                if not setup:
                    continue
                self.assertIn(setup['source'], ('installed', 'apk'))
                self.assertEqual(setup['shadowMode'], setup['nativeConsistency'] == 'on')
                if state == 'clone':
                    self.assertEqual(setup['source'], 'installed')
                if state in ('authorized', 'default'):
                    self.assertFalse(setup['shadowMode'])
                if state == 'authorized':
                    self.assertEqual(setup['hostPermission'], 'READ_PHONE_STATE')
        self.assertEqual(counts, {'conditions': 18, 'off': 6, 'companion': 8})

    def test_bank_startup_with_network_warning(self):
        bank = next(a for a in c.DATA['apps'] if a['package'] == 'com.android.bankabc')
        self.assertEqual(c.version(bank), ('11.3.0', '118'))
        self.assertEqual(c.latest(bank), {k: 'configured' for k in c.DEVICES})
        self.assertEqual(c.issues(bank)['security'], ['mi17'])
        self.assertEqual(set(c.issues(bank)['unstable']), {'pad', 'mi12'})
        self.assertEqual(c.conditions(bank), ['conditions'])
        for lang, label in [('zh', '仅启动通过'), ('en', 'Startup only')]:
            html = c.appendix(lang)
            card = html.split('id="app-com.android.bankabc"', 1)[1].split('</article>', 1)[0]
            self.assertEqual(card.count(label), 1)
            self.assertIn(c.note(bank, lang), card)
            self.assertIn('id="issue-security"', html)

    def test_issues_are_grouped_by_latest_verdict_without_duplicates(self):
        for lang in ('zh', 'en'):
            html = c.issue_list(lang)
            for app in c.DATA['apps']:
                topics = c.issues(app)
                link = f'href="#app-{app["package"]}"'
                self.assertEqual(html.count(link), int(bool(topics)))
                if not topics:
                    continue
                self.assertTrue(c.note(app, lang), app['name'])
                bucket = c.result_bucket(app)
                section = html.split(f'id="issues-{bucket}"', 1)[1].split('</section>', 1)[0]
                self.assertIn(link, section)
                row = section.split(link, 1)[1].split('</li>', 1)[0]
                failures = [key for key, value in c.latest(app).items() if c.outcome(value) == 'fail']
                self.assertEqual(row.count('result-fail'), len(failures))
                for key in failures:
                    self.assertIn(c.tx(lang, *c.DEVICES[key]), row)
            for key in c.ISSUE_GROUPS:
                count = sum(key in c.issues(a) for a in c.DATA['apps'])
                if count:
                    tab = html.split(f'id="issue-{key}"', 1)[1].split('</a>', 1)[0]
                    self.assertIn(f'<b>{count}</b>', tab)

    def test_separate_records_have_independent_evidence(self):
        packages = {a['package'] for a in c.DATA['apps']}
        for entry in c.RETEST_DATA['supplemental']:
            pkg = entry['package']
            self.assertNotIn(pkg, packages)
            self.assertNotIn(pkg, c.RETEST)
            self.assertFalse(entry['inMatrix'])
            self.assertEqual(set(entry['history']['results']), set(c.DEVICES))
            self.assertFalse(entry['installed']['launchVerified'])
            self.assertEqual(set(entry['installed']['clones']), set(c.DEVICES))
            self.assertEqual(set(entry['installed']['direct']), set(c.DEVICES))
            self.assertFalse(entry['report']['verified'])
            for lang in ('zh', 'en'):
                html = c.supplemental_records(lang)
                self.assertEqual(html.count(f'id="app-{pkg}"'), 1)
                self.assertIn(entry['history']['version'], html)
                self.assertIn(entry['installed']['version'], html)
                self.assertIn(c.tx(lang, *entry['installed']['note']), html)
                self.assertIn(c.tx(lang, *entry['installed']['control']), html)
                self.assertIn(c.tx(lang, *entry['report']['note']), html)

    def test_mi17_follow_up(self):
        apps = {a["package"]: a for a in c.DATA["apps"]}
        expected = {
            'com.MobileTicket': 'pass',
            'com.aitutor.hippo': 'pass',
            'com.aurora.xiaohe.aidoctor': 'pass',
            'com.baidu.homework': 'pass',
            'com.greenpoint.android.mc10086.activity': 'pass',
            'com.htinns': 'pass',
            'com.kuaiduizuoye.scan': 'pass',
            'com.kugou.android': 'pass',
            'com.microsoft.emmx': 'stuck',
            'com.sinovatech.unicom.ui': 'exit',
            'com.tencent.qqmusic': 'pass',
            'com.umetrip.android.msky.app': 'clone',
            'com.vivo.easyshare': 'pass',
            'com.wuba.zhuanzhuan': 'pass',
        }
        for pkg, state in expected.items():
            self.assertEqual(c.latest(apps[pkg])["mi17"], state, pkg)

    def test_catalog_and_chart_totals(self):
        from collections import Counter
        apps = c.DATA['apps']
        self.assertEqual(len({a['package'] for a in apps}), len(apps))
        self.assertEqual(c.DATA['corpusCount'], len(apps))
        self.assertEqual(Counter(c.result_bucket(a) for a in apps),
                         {'stable': 231, 'repair': 12})
        self.assertEqual(Counter(r['status'] for r in c.CHART_ROWS),
                         {'stable': 88, 'repair': 9, 'excluded': 3})
        self.assertEqual(sum(r['tested'] == r['versionName'] for r in c.CHART_ROWS), 67)
        for a in apps:
            self.assertTrue((c.ROOT / a['icon']).is_file(), a['package'])
            self.assertEqual(set(c.latest(a)), set(c.DEVICES))
            if c.result_bucket(a) == 'review':
                self.assertNotIn('fail', map(c.outcome, c.latest(a).values()))

    def test_retested_devices_and_limitations(self):
        apps = {a['package']: a for a in c.DATA['apps']}
        self.assertEqual(c.result_bucket(apps['com.baidu.netdisk']), 'stable')
        self.assertEqual(c.latest(apps['com.xunlei.downloadprovider'])['mi12'], 'pass')
        self.assertEqual(c.issues(apps['com.xunlei.downloadprovider'])['background'], ['mi12'])
        self.assertEqual(c.setup_info(apps['com.youku.phone'], 'mi12')['source'], 'installed')
        self.assertEqual(c.latest(apps['com.ximalaya.ting.android'])['mi12'], 'pass')
        self.assertEqual(c.latest(apps['com.ximalaya.ting.android'])['pad'], 'pass')
        thunder = apps['com.xunlei.downloadprovider']
        self.assertEqual(c.latest(thunder)['mi17'], 'unstable')
        self.assertEqual(c.latest(thunder)['pad'], 'pass')

    def test_joint_retest_preserves_failures_and_explicit_conditions(self):
        apps = {a['package']: a for a in c.DATA['apps']}
        self.assertEqual(apps['com.alibaba.wireless']['alias'], '1688')
        for pkg in ('com.alibaba.wireless', 'com.tencent.wemeet.app', 'com.ss.android.article.lite',
                    'com.ximalaya.ting.android', 'com.netease.cloudmusic'):
            self.assertEqual(set(c.latest(apps[pkg]).values()), {'pass'}, pkg)
            self.assertNotIn('exit', c.issues(apps[pkg]))
        ding = apps['com.alibaba.android.rimet']
        self.assertEqual(c.latest(ding), dict(mi12='unstable', mi17='clone', pad='clone'))
        self.assertEqual(set(c.issues(ding)['import']), {'mi17', 'mi12'})
        self.assertEqual(c.latest(apps['com.xhey.xcamera'])['mi12'], 'exit')
        for pkg in ('cn.gov.tax.its', 'com.youku.phone', 'com.ct.client'):
            app = apps[pkg]
            self.assertEqual(set(c.latest(app).values()), {'clone'})
            self.assertEqual(c.conditions(app), ['conditions'])
            for device in c.DEVICES:
                self.assertEqual(c.setup_info(app, device)['source'], 'installed')
        bank = apps['com.yitong.mbank.psbc']
        self.assertEqual(c.latest(bank), dict(mi17='exit', pad='anr', mi12='pass'))
        self.assertIn('另一安装包', c.note(apps['com.ct.client'], 'zh'))
        self.assertEqual(c.latest(apps['com.ss.android.auto']), dict.fromkeys(c.DEVICES, 'pass'))
        self.assertEqual(c.issues(apps['com.snda.wifilocating'])['background'], list(c.DEVICES))
        deals = apps['com.ss.android.ugc.lifeservices']
        self.assertEqual(set(c.latest(deals).values()), {'configured'})
        self.assertNotIn('exit', c.issues(deals))
        for device in c.DEVICES:
            self.assertTrue(c.setup_info(deals, device)['locationOnRequest'])
            self.assertIn('开启定位权限启动兼容', c.setup_labels(deals, device, 'zh'))

    def test_phone_chart(self):
        chart = c.CHART_ROWS
        self.assertEqual([r['rank'] for r in chart], list(range(1, 101)))
        self.assertEqual(len({r['package'] for r in chart}), 100)
        apps = {a['package']: a for a in c.DATA['apps']}
        for row in chart:
            pkg = row['package']
            if pkg in apps:
                self.assertEqual((row['tested'], row['code']), c.version(apps[pkg]))
                self.assertEqual(row['status'], c.result_bucket(apps[pkg]))
            else:
                self.assertEqual(row['status'], 'excluded' if pkg in c.phone_ranking.IME else 'missing')
                self.assertEqual((row['tested'], row['code']), ('', ''))
        for lang in ('zh', 'en'):
            html = c.appendix(lang)
            self.assertEqual(html.count('class="chart-badge"'), len(c.RANKED))
            self.assertEqual(html.count('<tr data-group="covered"'), len(c.RANKED))
            self.assertEqual(html.count('<tr data-group='), 100)
            self.assertIn('#phone-top100', c.compatibility(lang))
            for pkg, r in c.RANKED.items():
                card = html.split(f'id="app-{pkg}"', 1)[1].split('</article>', 1)[0]
                self.assertIn(f'#{r["rank"]}</span>', card)
                self.assertIn(f'href="#app-{pkg}"', c.phone_ranking.section(lang, c.CHART, chart))

    def test_phone_chart_export(self):
        import csv
        with (c.ROOT / 'data/phone-top100.csv').open(encoding='utf-8-sig') as f:
            rows = list(csv.reader(f))[1:]
        self.assertEqual(len(rows), 100)
        for r, row in zip(c.CHART_ROWS, rows):
            self.assertEqual(len(row), 12)
            if r['status'] == 'excluded':
                self.assertEqual(row[8:], ['', '', '', ''])
            if r['status'] == 'stable':
                self.assertTrue(all('通过' in label for label in row[8:11]))
            if r['status'] == 'repair':
                self.assertTrue(set(row[8:11]) & {'退出','多开提醒','未通过','不稳定','无响应','停在启动页'})
            self.assertEqual(row[:7], [c.CHART['generatedAt'], str(r['rank']), r['name'],
                                       r['package'], r['versionName'] or '', r['tested'], r['code']])

    def test_chart_does_not_transfer_results_to_similar_names(self):
        app = c.DATA['apps'][0]
        item = dict(package='different.package', name=app['name'], versionName=c.version(app)[0])
        row, = c.phone_ranking.join_chart({'apps': [item]}, [app], c.version, c.result_bucket)
        self.assertEqual(row['status'], 'missing')
        self.assertFalse(row['tested'])

    def test_rendered_reports(self):
        for lang in ('zh', 'en'):
            html = (c.ROOT / c.report_link(lang)).read_text()
            self.assertEqual(html, c.appendix(lang))
            for key, device in c.ENV['devices'].items():
                self.assertIn(c.model(key, lang), html)
                self.assertIn(f"Android {device['android']} · API {device['api']}", html)
            for app in c.DATA['apps']:
                card = html.split('id="app-' + app['package'] + '"', 1)[1].split('</article>', 1)[0]
                rows = card.split('<dt>')[1:]
                self.assertEqual(len(rows), 3)
                for key, row in zip(c.DEVICES, rows):
                    for label in c.setup_labels(app, key, lang):
                        self.assertIn(label, row)


if __name__ == '__main__':
    unittest.main()
