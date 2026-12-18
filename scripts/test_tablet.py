import csv
import unittest
from unittest.mock import patch
from collections import Counter

import compatibility as c
import tablet


class TestTabletMatrix(unittest.TestCase):
    def test_current_coverage_and_mode_not_inferred_from_phone(self):
        self.assertEqual(set(c.LAYOUTS), set(tablet.OBSERVATIONS))
        self.assertEqual(len(c.LAYOUTS), len(c.DATA['apps']))
        self.assertEqual(Counter(c.LAYOUTS.values()), {
            'wide': 72, 'centered': 128, 'limited': 5, 'unknown': 4,
            'portrait': 22, 'companion': 7, 'failed': 5})
        for app in c.DATA['apps']:
            state = c.latest(app)['pad']
            key = c.LAYOUTS[app['package']]
            self.assertEqual(key == 'companion', state == 'COMPANION_PASS')
            self.assertEqual(key == 'failed', c.outcome(state) == 'fail')
            if state != 'COMPANION_PASS' and 'COMPANION_PASS' in c.latest(app).values():
                self.assertIn(key, tablet.NORMAL)

    def test_stale_build_or_mode_does_not_inherit_observation(self):
        app = c.DATA['apps'][0]
        package = app['package']
        version, code = c.version(app)
        for test_version, state in [((version, '0'), c.latest(app)['pad']),
                                    ((version + '.1', code), c.latest(app)['pad']),
                                    ((version, code), 'COMPANION_PASS')]:
            with self.assertRaises(ValueError):
                tablet.classify(package, test_version, state, 'pass')
        with self.assertRaises(ValueError):
            tablet.classify('unknown.package', (version, code), 'PASS', 'pass')

    def test_large_screen_flag_is_reviewed_separately(self):
        self.assertIs(tablet.adapted('cn.wps.moffice_eng'), True)
        self.assertIs(tablet.adapted('com.tencent.mm'), False)
        self.assertTrue(any(layout == 'wide' and not tablet.adapted(pkg)
                            for pkg, layout in c.LAYOUTS.items()))
        for pkg in c.LAYOUTS:
            self.assertIs(type(tablet.adapted(pkg)), bool)
        app = c.DATA['apps'][0]
        record = tablet.OBSERVATIONS[app['package']]
        for bad in (1, 'false', None):
            with patch.dict(record, largeScreenAdapted=bad), self.assertRaises(ValueError):
                tablet.classify(app['package'], c.version(app), c.latest(app)['pad'], 'pass')

    def test_visible_columns_match_full_csv(self):
        with (tablet.DATA / 'app-matrix.csv').open(encoding='utf-8-sig', newline='') as f:
            rows = list(csv.reader(f))[1:]
        self.assertEqual(len(rows), 243)
        for app, row in zip(c.DATA['apps'], rows):
            key = c.LAYOUTS[app['package']]
            self.assertEqual(row[:4], [app['name'], app['package'], *c.version(app)])
            self.assertEqual(len(row), 11)
            self.assertEqual(row[9], tablet.fit_label(tablet.adapted(app["package"]), "zh"))
            self.assertEqual(row[7:9], [tablet.mode(key, 'zh'), tablet.label(key, 'zh')])
        for lang in ('zh', 'en'):
            html = c.appendix(lang)
            for private in ('.local/compat-lab', '/Users/', 'data-pics=', 'file://'):
                self.assertNotIn(private, html)
            self.assertIn('id="tablet-layout"', html)
            self.assertIn('id="large-screen"', html)
            for app in c.DATA['apps']:
                card = html.split('id="app-' + app['package'] + '"', 1)[1].split('</article>', 1)[0]
                flag = tablet.adapted(app['package'])
                self.assertIn(f'data-large-screen="{str(flag).lower()}"', card)
                self.assertIn(f'<strong>{tablet.fit_label(flag, lang)}</strong>', card)
            for k, n in Counter(c.LAYOUTS.values()).items():
                self.assertEqual(html.count(f'data-layout="{k}"'), n)
                self.assertEqual(html.count(tablet.format_cell(k, lang)), n)
