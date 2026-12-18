"""Version-specific tablet observations, separate from per-device launch verdicts."""
import csv
from collections import Counter
from html import escape
import json
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / 'data'
OBSERVATIONS = json.loads((DATA / 'tablet-layout.json').read_text())
# A successful test under one mode does not establish that it is required.
LABELS = {
    'wide': ('横屏展开', 'Landscape'),
    'centered': ('竖屏居中', 'Centered portrait'),
    'portrait': ('竖持实测', 'Tablet upright'),
    'limited': ('显示受限', 'Limited display'),
    'unknown': ('布局待确认', 'Layout unverified'),
    'companion': ('竖屏伴随', 'Portrait companion'),
    'failed': ('平板未通过', 'Tablet failed'),
}
NORMAL = ('wide', 'centered', 'portrait', 'limited', 'unknown')


def classify(package, version, pad_result, outcome):
    record = OBSERVATIONS.get(package)
    if not record or (record['version'], record['code']) != tuple(version) or record['padResult'] != pad_result:
        raise ValueError(f'Review tablet evidence for {package} {version}')
    if type(record.get('largeScreenAdapted')) is not bool:
        raise ValueError(f'Missing large-screen assessment for {package}')
    key = record['layout']
    if record['largeScreenAdapted'] and key not in NORMAL:
        raise ValueError(f'Inconsistent large-screen assessment for {package}')
    if key not in LABELS or (key == 'companion') != (pad_result == 'COMPANION_PASS'):
        raise ValueError(f'Inconsistent tablet mode for {package}')
    if (key == 'failed') != (outcome == 'fail') or outcome not in ('pass', 'fail'):
        raise ValueError(f'Check tablet outcome for {package}')
    return key


def adapted(package):
    return OBSERVATIONS[package]['largeScreenAdapted']


def fit_label(value, lang):
    return (('是', 'Yes') if value else ('否', 'No'))[lang == 'en']


def mode(key, lang):
    text = ('无需伴随', 'Standard mode') if key in NORMAL else (
        ('伴随通过', 'Companion mode') if key == 'companion' else ('未通过', 'Not passed'))
    return text[lang == 'en']


def label(key, lang):
    return LABELS[key][lang == 'en']


def format_cell(key, lang):
    detail = label(key, lang)
    if key in ('failed', 'companion'):
        return f'<span class="pad-mode pad-{key}">{detail}</span>'
    return (f'<span class="pad-mode pad-{key}">{mode(key, lang)}</span>'
            f'<small class="pad-detail">{detail}</small>')


def controls(layouts, lang):
    en = lang == 'en'
    totals = Counter(layouts.values())
    count = sum(totals[k] for k in NORMAL)
    names = [('normal', ('无需竖屏伴随', 'Standard mode')[en], count)]
    names.extend((k, label(k, lang), totals[k]) for k in ('companion', 'failed'))
    options = [f'<option value="{k}">{escape(name)} · {n}</option>' for k, name, n in names]
    options.append('<optgroup label="' + ('Standard layouts' if en else '常规模式下的显示效果') + '">')
    options.extend(f'<option value="{k}">{label(k, lang)} · {totals[k]}</option>' for k in NORMAL if totals[k])
    options.append('</optgroup>')
    return (f'<label>{"Tablet display" if en else "平板显示"}<select id="tablet-layout">'
            f'<option value="">{"All layouts" if en else "全部显示方式"}</option>{"".join(options)}</select></label>')


def overview(layouts, lang):
    totals = Counter(layouts.values())
    regular = sum(totals[k] for k in NORMAL)
    companion, failed = totals['companion'], totals['failed']
    fits = sum(adapted(pkg) for pkg in layouts)
    if lang == 'en':
        text = f'Xiaomi Pad 6S Pro · {fits} apps show a layout adapted to the large screen.'
        detail = ('Yes means we saw a useful large-screen layout such as split panes, a wider grid or a full canvas. '
                  'No includes unverified cases. Simply stretching a phone screen does not qualify. '
                  f'{regular} apps opened in standard mode, {companion} passed in portrait Companion Mode and {failed} did not pass. '
                  'Standard mode means the app opened without Companion Mode under the listed conditions. '
                  'A centered portrait window is still standard mode. Landscape describes the captured screen only. '
                  'Limited display includes missing content. Protected or inconclusive images are marked unverified. '
                  'A Companion Mode pass does not rule out other modes.')
    else:
        text = f'小米平板 6S Pro · 已确认 {fits} 款适配大屏'
        detail = ('「是」表示实测页面有分栏、多列重排或能充分利用宽屏的画布等布局。「否」包含仅拉伸、竖屏居中和证据不足的情况。'
                  f'{regular} 款无需伴随，{companion} 款通过竖屏伴随启动，{failed} 款未通过。'
                  '「无需伴随」表示按所列条件在普通模式下启动成功。系统把竖屏应用居中显示也属于普通模式。'
                  '「横屏展开」只描述已观察到的页面，不代表所有页面都适配。竖持实测表示测试时平板竖放。'
                  '部分内容缺失或裁切标为显示受限。受截图保护等原因无法判断布局时单独注明。'
                  '伴随通过只表示该模式已验证，其他模式仍可能可用。')
    return f'<details class="pad-help"><summary>{text}</summary><p>{detail}</p></details>'


def export(apps, versions, layouts, details):
    fields = ['应用', '包名', '版本', '构建号', '小米 17 Pro Max', '小米平板 6S Pro', '小米 12 Pro',
              '平板模式', '平板显示', '大屏适配', '使用说明']
    with (DATA / 'app-matrix.csv').open('w', encoding='utf-8-sig', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(fields)
        for app in apps:
            pkg = app['package']
            devices = details[pkg]
            key = layouts[pkg]
            row = [app['name'], pkg, *versions(app), *devices[:3], mode(key, 'zh'), label(key, 'zh'),
                   fit_label(adapted(pkg), 'zh'), devices[3]]
            writer.writerow(["'" + str(s) if str(s).lstrip().startswith(('=', '+', '-', '@')) else s for s in row])
