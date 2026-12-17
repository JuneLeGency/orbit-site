"""Import an AMarkets phone chart and join the public matrix only at render time."""
import csv
from collections import Counter
from datetime import datetime
from html import escape as esc
import json
from pathlib import Path
import re

DATA = Path(__file__).resolve().parents[1] / 'data'
CHART = DATA / 'phone-top100.json'
IME = {'com.iflytek.inputmethod', 'com.sohu.inputmethod.sogou', 'com.ziipin.softkeyboard'}


def snapshot(raw):
    if (raw['device'], raw['board'], raw['rankDevice']) != ('phone', 'app', 'phone'):
        raise ValueError('Expected the phone app chart')
    if raw['cache']['hit'] or raw['gaps'] or any(s['status'] != 'ok' for s in raw['sources']):
        raise ValueError('Refresh the chart and review coverage gaps before publishing')
    sources = {s['channel']: s['count'] for s in raw['sources']}
    if set(sources) != {'oppo', 'vivo', 'xiaomi'} or min(sources.values()) <= 0:
        raise ValueError('Review the chart attribution')
    rows = sorted(raw['overall'], key=lambda a: a['rank'])[:100]
    if [r['rank'] for r in rows] != list(range(1, 101)) or len({r['package'] for r in rows}) != 100:
        raise ValueError('Expected 100 distinct packages with consecutive ranks')
    for row in rows:
        if not re.fullmatch(r'[a-zA-Z0-9_.]+', row['package']) or not row['name'].strip():
            raise ValueError('Invalid listing')
        if ('输入法' in row['name'] or '键盘' in row['name']) and row['package'] not in IME:
            raise ValueError('Review input method exclusions')
    return dict(source='AMarkets', generatedAt=raw['generatedAt'], board='app', device='phone',
                methodology=raw['methodology']['version'], sources=sources,
                apps=[{k: row[k] for k in ('rank', 'package', 'name', 'versionName')} for row in rows])


def join_chart(chart, apps, version, bucket):
    matrix = {app['package']: app for app in apps}
    for item in chart['apps']:
        pkg = item['package']
        app = matrix.get(pkg)
        if pkg in IME and app:
            raise ValueError('Input method in the startup matrix')
        status = bucket(app) if app else ('excluded' if pkg in IME else 'missing')
        tested, code = version(app) if app else ('', '')
        yield dict(item, status=status, tested=tested, code=code,
                   keywords=' '.join((app['name'], app.get('alias', ''))) if app else '')


def export(chart, rows, device_notes):
    labels = dict(stable='三机通过', repair='有设备未通过', review='待复核', missing='未覆盖', excluded='输入法不计入')
    with (DATA / 'phone-top100.csv').open('w', encoding='utf-8-sig', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(['AMarkets 榜单时间', '名次', '应用', '包名', '榜单版本', '实测版本', '实测版本号', '实测结果', '小米 17 Pro Max', '小米平板 6S Pro', '小米 12 Pro', '使用说明'])
        for r in rows:
            fields = [chart['generatedAt'], r['rank'], r['name'], r['package'], r['versionName'] or '',
                      r['tested'], r['code'], labels[r['status']], *device_notes.get(r['package'], ('', '', '', ''))]
            writer.writerow(["'" + str(f) if str(f).lstrip().startswith(('=', '+', '-', '@')) else f for f in fields])


def section(lang, chart, rows):
    def t(zh, en):
        return zh if lang == 'zh' else en
    date = datetime.fromisoformat(chart['generatedAt']).strftime('%Y-%m-%d %H:%M %z')
    counts = Counter(row['status'] for row in rows)
    covered = sum(counts[k] for k in ('stable', 'repair', 'review'))
    same = sum(bool(r['tested']) and r['tested'] == r['versionName'] for r in rows)
    summary = t(f'不计 {counts["excluded"]} 款输入法，{covered} 款有测试记录，{counts["stable"]} 款三机通过。',
                f'Excluding {counts["excluded"]} keyboards, {covered} apps have test records and {counts["stable"]} passed on all three devices.')
    if covered != same:
        summary += t(f'其中 {covered - same} 款与榜单版本不同，请以实测版本为准。',
                     f'For {covered - same} apps the tested version differs from the listing. Results apply to the tested versions.')
    filters = [('all', t('全部', 'All'), len(rows)), ('covered', t('已覆盖', 'Covered'), covered),
               ('missing', t('未覆盖', 'Not covered'), counts['missing']),
               ('excluded', t('输入法不计入', 'Keyboards excluded'), counts['excluded'])]
    filters[2:2] = [('stable', t('三机通过', 'Passed'), counts['stable']),
                    ('repair', t('有问题', 'With issues'), counts['repair']),
                    ('review', t('待复核', 'Needs review'), counts['review'])]
    buttons = ''.join(f'<button type="button" data-chart-filter="{key}" aria-pressed="{str(key=="all").lower()}">{label} <b>{n}</b></button>'
                      for key, label, n in filters if n)
    labels = dict(stable=('pass', t('三机通过', 'Passed on all three')),
                  repair=('fail', t('有设备未通过', 'Some devices failed')),
                  review=('review', t('待复核', 'Needs review')),
                  missing=('missing', t('未覆盖', 'Not covered')),
                  excluded=('excluded', t('输入法不计入', 'Keyboard excluded')))
    entries = []
    for r in rows:
        color, label = labels[r['status']]
        group = 'covered' if r['tested'] else r['status']
        name = esc(r['name'])
        pkg = esc(r['package'])
        if group == 'covered':
            name = f'<a href="#app-{pkg}">{name} <span aria-hidden="true">↘</span></a>'
        key = esc(f'{r["name"]} {r["package"]} {r["keywords"]} #{r["rank"]}')
        entries.append(f'''<tr data-group="{group}" data-result="{r['status']}" data-search="{key}">
          <td class="chart-rank">{r["rank"]}</td><th scope="row">{name}<code>{pkg}</code></th>
          <td class="chart-version" data-label="{t('榜单','Chart')}">{esc(r['versionName'] or '—')}</td>
          <td class="chart-version" data-label="{t('实测','Tested')}">{esc(r['tested'] or '—')}</td>
          <td><span class="result-pill result-{color}">{label}</span></td></tr>''')
    return f'''<section id="phone-top100" aria-labelledby="chart-title">
    <div class="chart-heading"><h2 id="chart-title">{t('Android 手机应用综合榜 Top 100','Top 100 Android phone apps')}</h2>
    <a class="text-link" href="data/phone-top100.csv" download>{t('下载对照表','Download CSV')} ↓</a></div>
    <p class="chart-summary">{summary}</p>
    <p class="chart-source">{t('AMarkets 综合指数 · OPPO 总榜、vivo 和小米下载榜','AMarkets composite index · OPPO overall, vivo and Xiaomi downloads')} · {date}</p>
    <div class="chart-tools"><div class="chart-filters" role="group" aria-label="{t('榜单覆盖','Chart coverage')}">{buttons}</div>
    <input type="search" id="chart-search" aria-label="{t('搜索榜单','Search the chart')}" placeholder="{t('搜索榜单应用或包名','Search chart by app or package')}"></div>
    <table class="chart-table" aria-labelledby="chart-title">
    <thead><tr><th>#</th><th>{t('应用','App')}</th><th>{t('榜单版本','Chart version')}</th><th>{t('实测版本','Tested version')}</th><th>{t('实测结果','Test result')}</th></tr></thead>
    <tbody>{''.join(entries)}</tbody></table>
    <p id="chart-count" aria-live="polite"></p>
    <div class="catalog-actions"><button type="button" id="chart-expand" class="button primary" hidden>{t('查看更多排名','Show more rankings')} <span aria-hidden="true">↓</span></button></div></section>'''


if __name__ == '__main__':
    import sys
    data = snapshot(json.loads(Path(sys.argv[1]).read_text()))
    CHART.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
