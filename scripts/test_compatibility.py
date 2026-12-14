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
        self.assertEqual(counts, {'conditions': 13, 'off': 5, 'companion': 8})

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
