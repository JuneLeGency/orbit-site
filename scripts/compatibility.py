from datetime import date
from pathlib import Path
from html import escape as e
import json,collections
import tablet
import phone_ranking
from site_header import site_header
ROOT=Path(__file__).resolve().parents[1]
DATA=json.loads((ROOT/'data/apps.json').read_text());NATIVE=json.loads((ROOT/'data/native-checks.json').read_text())
STATUS={'STARTUP_WINDOW_STABLE':('启动观察稳定','Stable startup window'),'INCONCLUSIVE':('需复核','Inconclusive'),'OBSERVED_UNSTABLE':('观察到不稳定','Instability observed'),'NOT_SUPPORTED':('该样本不支持','Sample unsupported'),'NO_RECORD':('未取得记录','No record')}
SECTIONS={'观测边界与安全状态':'Observation scope and security state','身份与 Framework':'Identity and framework','Binder 与系统服务':'Binder and system services','文件、FD 与路径':'Files, file descriptors and paths','进程与 Procfs':'Processes and procfs','ART、Linker 与 Maps':'ART, linker and memory maps','CPU、ABI 与页大小':'CPU, ABI and page size','对象跨接口一致性':'Object consistency across interfaces'}
def tx(lang,a,b):return a if lang=='zh'else b
def report_link(lang):return 'compatibility'+('.en'if lang=='en'else'')+'.html'
PASSED = {'PASS', 'HOME_VISIBLE', 'COMPANION_PASS', 'LOGIN_REQUIRED',
          'PARENTAL_REQUIRED', 'ONBOARDING_REACHED', 'pass', 'clone', 'default', 'authorized', 'configured'}
FAILED = {'LAUNCH_FAILED', 'HOME_NOT_REACHED', 'failed', 'anr', 'permission', 'classes', 'unstable', 'stuck', 'warning', 'exit'}
RETEST_DATA = json.loads((ROOT/'data/startup-retest.json').read_text())
UPDATED = date.fromisoformat(RETEST_DATA['date'])
RETEST = {a['package']: a for a in RETEST_DATA['apps']}
DEVICES = {'mi17': ('小米 17', 'Xiaomi 17'), 'pad': ('小米平板', 'Xiaomi Pad'), 'mi12': ('小米 12', 'Xiaomi 12')}

def version(app):
 row = RETEST.get(app['package'], app)
 return row['version'], row['versionCode']

def latest(app):
 results = dict(app['results'])
 if followup := RETEST.get(app['package']):
  # A device verdict belongs to the exact version and build tested.
  tested = tuple(followup.get('mi17Build', [app['version'], app['versionCode']]))
  results['mi17'] = (followup.get('mi17', results['mi17'])
                     if tested == version(app) else 'version_pending')
  results.update(mi12=followup['mi12'], pad=followup['pad'])
 return results

def outcome(state):
 return 'pass' if state in PASSED else 'fail' if state in FAILED else 'review'

def totals():
 results = [latest(app).values() for app in DATA['apps']]
 return (sum(all(outcome(s)=='pass' for s in row) for row in results),
         sum(any(outcome(s)=='fail' for s in row) for row in results))

def progress(lang):
 passed, _ = totals()
 total = len(DATA['apps'])
 return tx(lang, f'{passed} / {total} 款三机启动通过（{passed/total:.2%}）。', f'{passed} of {total} apps passed startup on all three devices ({passed/total:.2%}).')

def teaser(lang):
 total=len(DATA['apps'])
 categories=len({a['category'] for a in DATA['apps']})
 t=lambda a,b:tx(lang,a,b);link=report_link(lang)
 out=f'<section class="app-showcase"><div class="app-showcase-top"><div><p class="eyebrow">APP COMPATIBILITY</p><h2>{t(f"{total} 款应用，{categories} 个类别。",f"{total} apps. {categories} categories.")}</h2></div><p>{t("微信、抖音、京东、WPS，还有阅读、工具、医疗和出行应用。逐项查看版本和三机复测结果。","WeChat, Douyin, JD, WPS, plus reading, utilities, health and travel apps. Check the versions and three-device results for each.")}</p></div><div class="app-list real-icons">'
 for a in DATA['apps'][:32]:out+=f'<a class="app-tile" href="{link}#app-{e(a["package"])}"><img class="app-icon" src="{a["icon"]}" width="64" height="64" loading="lazy" alt=""><strong>{e(a["name"])}</strong></a>'
 return out+f'</div><div class="catalog-teaser-foot"><p class="matrix-note">{progress(lang)}</p><a class="button primary" href="{link}#app-catalog">{t(f"浏览全部 {total} 款",f"Browse all {total} apps")} ↗</a></div></section>'
def compatibility(lang):
 t=lambda a,b:tx(lang,a,b);link=report_link(lang);evidence='evidence'+('.en'if lang=='en'else'')+'.html'
 s=f'<section class="section compat-section four-dimensions" id="compatibility"><div class="section-heading"><p class="eyebrow">COMPATIBILITY / FOUR DIMENSIONS</p><h2>{t("系统、应用、加固，","Android, apps, hardening,")}<br>{t("还有原生一致性。","and native consistency.")}</h2><p>{t("能装在哪个 Android 版本，哪些应用跑过，遇到加固时表现如何，原生接口是否一致。四个维度分别验证。","Which Android versions have been tested? Which apps run? How do protection mechanisms behave? Are native interfaces consistent? We track these separately.")}</p></div><nav class="compat-dimension-nav" aria-label="{t("兼容性维度","Compatibility dimensions")}">'
 for num,anchor,zh,en in [('01','android-support','Android 版本','Android versions'),('02','app-coverage','应用覆盖面','App coverage'),('03','hardening','加固场景','App hardening'),('04','native-consistency','原生一致性','Native consistency')]:s+=f'<a href="#{anchor}"><span>{num}</span>{t(zh,en)} <b>↘</b></a>'
 s+=f'</nav><article class="compat-panel" id="android-support"><div class="compat-panel-title"><span>01 / ANDROID</span><h3>{t("版本和设备，分别列清楚。","Versions and devices, listed separately.")}</h3></div><div class="table-wrap"><table><thead><tr><th>Android</th><th>{t("验证环境","Environment")}</th><th>{t("已核对的范围","Reviewed scope")}</th></tr></thead><tbody>'
 for ver,zz,ee,zz2,ee2 in [('13 / API 33','小米 10 · 真机','Xiaomi 10 · Physical device','JNI 初始化、状态隔离、基础网络与定位','JNI initialization, state isolation, basic network and location'),('15 / API 35','小米 12 Pro · 真机','Xiaomi 12 Pro · Physical device','核心组件、Agent、内存与流量检查','Core components, agent, memory and traffic inspection'),('16 / API 36','小米 17 Pro（早期验证）、小米平板 6S Pro 12.4 · 真机','Xiaomi 17 Pro (earlier tests) and Xiaomi Pad 6S Pro 12.4 · Physical devices','基础组件；平板另有横屏与小窗实拍','Core components; separate tablet landscape and floating-window capture'),('17 / API 37','小米 17 Pro Max · 真机，另测 ARM64 模拟器','Xiaomi 17 Pro Max · Physical device, plus ARM64 emulator','真机验证应用启动。模拟器验证 4 KB / 16 KB、原生库加载和 Agent UI','App startup on the phone. The emulator covers 4 KB and 16 KB pages, native library loading and Agent UI')]:s+=f'<tr><td><strong>{ver}</strong></td><td>{t(zz,ee)}</td><td>{t(zz2,ee2)}</td></tr>'
 s+=f'</tbody></table></div><p class="matrix-note">{t("以上为不同制品的限定场景记录，模拟器与真机分列。Android 14 未纳入本次已核对档案；16 KB 验证不等于所有旧版 SO 都兼容。","These are scoped records from different builds. Emulator and device results are separate. Android 14 is not in this reviewed archive; 16 KB tests do not establish compatibility with every legacy SO.")} <a href="{evidence}">{t("详细范围","Details")} ↗</a></p></article>'
 models=' · '.join(f'{model(key,lang)} / Android {ENV["devices"][key]["android"]}' for key in DEVICES)
 s+=f'<article class="compat-panel" id="app-coverage"><h3>{t("三机应用复测","Three-device app tests")}</h3><p>{progress(lang)} {t("按应用查看每台设备的结果、使用条件和已知问题。","Check each app’s device results, setup and known issues.")}</p><p>{models}</p><a class="text-link" href="{link}#test-environment">{t("测试环境与通过条件","Test environment and conditions")} ↗</a> · <a class="text-link" href="{link}#app-catalog">{t("逐款查看","View app results")} ↗</a> · <a class="text-link" href="{link}#phone-top100">{t(f"手机榜 Top 100 已测 {len(RANKED)} 款（不含输入法）",f"Top 100 phone apps · {len(RANKED)} covered")} ↗</a></article>'
 s+=f'<article class="compat-panel" id="hardening"><div class="compat-panel-title"><span>03 / APP HARDENING</span><h3>{t("按保护机制验证，不只看壳的名字。","Test the mechanism, not just the packer name.")}</h3></div><div class="hardening-grid">'
 hard=[('Native code integrity','原生代码完整性','libc / linker 文件与内存代码视图；工行、每日记有特定版本启动修复记录。','File and memory code views for libc / linker. Specific ICBC and Daily Diary versions have startup-fix records.','限定场景有正例','Scoped positive results'),('ELF / JNI / dynamic loading','ELF、JNI 与动态加载','APK 内 SO、动态库依赖与动态代码路径；按实际 APK、ABI 和页大小核对。','Embedded SO files, native dependencies and dynamic-code paths, checked against the APK, ABI and page size.','按样本验证','Sample-specific validation'),('Direct system calls / procfs','直接系统调用与 procfs','覆盖常规 libc 调用之外的接口与进程视图；当前基础检测仍有 9 项差异。','Interfaces beyond conventional libc calls and process views; the current baseline still has 9 failed checks.','仍有已知差异','Known differences remain'),('ART / class loading','ART 与类加载','原调用、类加载与线程栈适配；微信有特定版本启动修复记录。','Original-call, class-loading and thread-stack adaptation; a specific WeChat version has a startup-fix record.','限定场景有正例','Scoped positive results'),('Multi-process / signals','多进程与信号处理','服务重建、子进程与信号语义分别验证；财联社受控崩溃重建通过不等于长期稳定。','Service recovery, child processes and signal semantics are checked separately. Controlled CLS crash recovery is not an endurance pass.','按具体合同验证','Contract-specific validation'),('RASP / anti-tampering','运行时自保护与防篡改','包括 Promon Shield 相关样本研究。汇丰香港的风险提示和启动退出见应用专项记录。点点穿书 3.9.9.9 在小米 12 和平板启动通过，小米 17 仍会闪退。','Includes research on Promon Shield samples. See the separate HSBC HK record for the device warning and startup exit. Diandian Chuanshu 3.9.9.9 launches on Xiaomi 12 and Pad, but crashes on Xiaomi 17.','未全面通过','Not fully validated')]
 for term,title,zh,en,status,statuse in hard:s+=f'<div class="hardening-item"><span class="mini-label">{term}</span><h4>{t(title,term)}</h4><p>{t(zh,en)}</p><span class="scope-tag">{t(status,statuse)}</span></div>'
 s+=f'</div><p class="matrix-note">{t("不按厂商品牌宣称“全版本加固通吃”；特定应用的启动正例不能推广到同厂商全部产品。","No blanket claim covers every protection vendor or version. A startup result for one app does not apply to all products from the same vendor.")}</p></article>'
 s+=f'<article class="compat-panel" id="native-consistency"><div class="compat-panel-title"><span>04 / NATIVE CONSISTENCY</span><h3>{t("检测项和通过数，直接公开。","The checks and results are visible.")}</h3></div><div class="native-headline"><div><strong>58<span> / 77</span></strong><p>{t("系统一致性基础检测通过","System-consistency baseline checks passed")}</p></div><div><strong>31<span> / 48</span></strong><p>{t("其中 Native 相关检测通过","Native-related checks passed within that baseline")}</p></div></div><div class="result-bar" aria-hidden="true"><i style="flex:58" class="result-pass"></i><i style="flex:9" class="result-fail"></i><i style="flex:7" class="result-unknown"></i><i style="flex:2" class="result-ns"></i><i style="flex:1" class="result-info"></i></div><div class="result-legend"><span>58 PASS</span><span>9 FAIL</span><span>7 INCONCLUSIVE</span><span>2 NOT_SUPPORTED</span><span>1 INFO</span></div><p>{t("Native 相关检查涉及文件与 FD、进程与 procfs、ART / Linker / 内存映射、CPU / ABI / 页大小，以及对象跨接口一致性。下表按同一批原始结果分组。","Native-related checks cover files and FDs, processes and procfs, ART / linker / memory maps, CPU / ABI / page size, and object consistency across interfaces. The table groups one recorded run.")}</p><div class="table-wrap"><table><thead><tr><th>{t("原生检测方向","Native check area")}</th><th>PASS</th><th>{t("总项数","Total")}</th><th>{t("其余状态","Other results")}</th></tr></thead><tbody>'
 checks=[c for c in NATIVE['checks']if c['nativeRelated']]
 for sec in dict.fromkeys(c['section']for c in checks):
  rr=[c for c in checks if c['section']==sec];count=collections.Counter(c['status']for c in rr);others=' · '.join(f'{v} {k}'for k,v in count.items()if k!='PASS');s+=f'<tr><td>{t(sec,SECTIONS[sec])}</td><td>{count["PASS"]}</td><td>{len(rr)}</td><td>{others}</td></tr>'
 s+=f'</tbody></table></div><p class="matrix-note">{t("固定记录：2026-10-29，小米 12 Pro / API 35，de35bed9，Probe 1a078569。48 项是按 SYSCALL / NATIVE / LIBC / LINKER / XVIEW 检测 ID 归类的子集；不是 48 个互相独立的功能。专项历史数据另列，不与 77 项相加。","Fixed record: October 29, 2026, Xiaomi 12 Pro / API 35, de35bed9, Probe 1a078569. The 48-check subset uses SYSCALL / NATIVE / LIBC / LINKER / XVIEW IDs; it is not 48 independent features. Historical specialized suites are separate and are not added to the 77 checks.")}</p><a class="text-link" href="{link}#native-checklist">{t("查看全部 77 项及 9 项未通过结果","Inspect all 77 checks and the 9 failures")} ↗</a></article>'
 s+=f'<aside class="terminology"><p class="eyebrow">TERMINOLOGY</p><h3>{t("“影子模式”对应什么技术？","What does “Shadow Mode” refer to?")}</h3><p>{t("官网采用“Native 系统调用兼容层”描述原产品中的“影子模式”：通过系统调用拦截、路径与 procfs 视图投影、文件描述符语义适配，处理原生调用的兼容性。原生代码完整性与跨接口一致性是另外需要验证的性质。","This site calls the original product’s “Shadow Mode” the native system-call compatibility layer: system-call interposition, path and procfs view projection, and file-descriptor semantic adaptation. Native-code integrity and consistency across interfaces are properties that require separate validation.")}</p><div class="term-chips"><span>System-call interposition</span><span>Procfs view consistency</span><span>FD / OFD semantics</span><span>Native code integrity</span></div><p class="matrix-note">{t("Seccomp-BPF 是系统调用过滤机制，不等于完整虚拟机或完整安全沙箱；此处也不宣称拥有独立的内核 mount namespace。","Seccomp-BPF is a system-call filtering mechanism, not a full virtual machine or complete security sandbox. This does not claim an independent kernel mount namespace.")} <a href="https://docs.kernel.org/userspace-api/seccomp_filter.html">Linux Seccomp</a> · <a href="https://man7.org/linux/man-pages/man5/proc.5.html">proc(5)</a></p></aside><div class="compat-details"><article><span class="mini-label">TIKTOK</span><h3>{t("TikTok，不插卡也能看。","TikTok, without a SIM card.")}</h3><p>{t("已在无蜂窝模块的小米 Wi-Fi 平板上实测：无需 SIM 卡，访客模式加载、切换并播放推荐视频。使用时仍需可访问 TikTok 的网络；未验证国内网络直连。","Verified on a Wi-Fi-only Xiaomi tablet with no cellular radio: guest recommendations loaded, switched, and played without a SIM. A network that can reach TikTok is still required; direct mainland connectivity has not been verified.")}</p></article><article><span class="mini-label">READ THE RECORDS</span><h3>{t("历史矩阵与专项结果都保留。","Keep the matrix and targeted results.")}</h3><p><a href="{link}">{t("完整兼容性目录与检测清单","Full compatibility catalog and check list")} ↗</a></p><p><a href="{evidence}">{t("Agent、手机和平板实拍说明","Agent, phone and tablet capture notes")} ↗</a></p></article></div></section>'
 return s
ISSUE_GROUPS = {
 'exit': ('闪退或退出', 'Crashes and exits'),
 'unstable': ('启动不稳定', 'Unstable startup'),
 'stuck': ('停在启动页', 'Stuck on splash screen'),
 'anr': ('无响应', 'Not responding'),
 'background': ('后台运行', 'Background activity'),
 'slow': ('启动较慢', 'Slow startup'),
 'warning': ('多开提醒', 'Multiple-instance warning'),
 'import': ('APK 导入限制', 'APK import limitations'),
 'content': ('首页内容未显示', 'Missing home screen content'),
 'classes': ('类加载异常', 'Class-loading errors'),
 'permission': ('系统权限拒绝', 'System permission denials'),
 'security': ('应用安全提示', 'App security warnings'),
 'review': ('待复核应用', 'Apps to retest'),
 'other': ('其他启动异常', 'Other startup issues'),
}

# Confirmed symptoms for records that otherwise only carry a generic failure verdict.
EXIT_APPS = {
 'com.alihealth.llm.assistant', 'com.android.bankabc', 'com.cyclotron.in',
 'com.faloo.BookReader4Android', 'com.kuaishou.nebula', 'com.psyone.brainmusic',
 'com.putao.KidReading.bookbook', 'com.sfacg', 'com.smile.gifmaker',
 'com.spa.magic_spa', 'com.gszc.yuqiu', 'com.adinnet.financialwaiter',
 'com.touchtv.touchtv', 'com.ygkj.chelaile.standard', 'com.jiaming.qiming',
 'com.zhuying.zq', 'com.zszyysc.game', 'com.xingin.xhs', 'com.taobao.idlefish',
}

def issue_group(package, device, state):
 if state in ISSUE_GROUPS:
  return state
 if outcome(state) == 'review':
  return 'review'
 if package == 'cn.com.langeasy.EasyListen':
  return 'anr'
 if package in {'com.yz.studio.pysq', 'com.yz.studio.tts'}:
  return 'classes'
 if package in EXIT_APPS and not (device == 'mi17' and package in {
     'com.android.bankabc', 'com.faloo.BookReader4Android'}):
  return 'exit'
 return 'other'

def issues(app):
 groups=collections.defaultdict(list)
 followup=RETEST.get(app['package'], app)
 for device,state in latest(app).items():
  if outcome(state) != 'pass':
   if outcome(state) == 'review' and result_bucket(app) == 'repair':
    continue
   groups[issue_group(app['package'],device,state)].append(device)
 for key,devices in followup.get('limits', {}).items():
  for device in devices:
   if device not in groups[key]:
    groups[key].append(device)
 return dict(groups)

def version_record(app):
 row=RETEST.get(app['package']) or RETEST_DATA.get('versionNotes',{}).get(app['package'], app)
 return row if row and (row['version'],row['versionCode'])==version(app) else {}

def note(app,lang):
 text=version_record(app).get('note')
 return tx(lang,*text) if text else ''

ENV = RETEST_DATA['testEnvironment']

def model(key,lang):
 name=ENV['devices'][key]['model']
 return name if lang=='en' else name.replace('Xiaomi Pad','小米平板').replace('Xiaomi','小米')

def setup_info(app,key):
 return version_record(app).get('testSetup',{}).get(key)

def conditions(app):
 results=latest(app)
 if any(state not in PASSED for state in results.values()):
  return []
 if 'COMPANION_PASS' in results.values():
  return ['companion']
 if not any(state in ('configured','clone','default','authorized') for state in results.values()):
  return []
 off=any(not setup_info(app,key)['shadowMode'] for key in DEVICES)
 return ['conditions','off'] if off else ['conditions']

def setup_labels(app,key,lang):
 t=lambda a,b:tx(lang,a,b)
 info=setup_info(app,key)
 if info is None:
  return []
 mode = {(True,'on'):('两项开启','Both on'), (False,'off'):('两项关闭','Both off'),
         (False,'inactive'):('关闭影子','Shadow off')}[info['shadowMode'],info['nativeConsistency']]
 labels=[t(*mode)]
 labels.append(t('导入 APK','APK import') if info['source']=='apk' else t('从已安装应用双开','Installed clone'))
 if info.get('locationOnRequest'):
  labels.append(t('开启定位权限启动兼容','Location startup compatibility on'))
 if info.get('hostPermission')=='READ_PHONE_STATE':
  labels.append(t('电话权限','Phone permission'))
 return labels

def test_environment(lang):
 t=lambda a,b:tx(lang,a,b)
 devices=''
 for key in DEVICES:
  device=ENV['devices'][key]
  passed=sum(latest(app)[key] in PASSED for app in DATA['apps'])
  devices+=f"""<li><strong>{e(model(key,lang))}</strong><span>Android {device['android']} · API {device['api']}</span>
   <small>{t('启动通过','Passed')} <b>{passed} / {len(DATA['apps'])}</b></small></li>"""
 return f"""<section id="test-environment" class="test-environment">
 <h2>{t("测试环境","Test environment")}</h2>
 <p>{e(ENV['host'])} · {t('包含不同日期的测试版结果。','Includes results from multiple test builds.')}</p>
 <ul class="test-devices">{devices}</ul>
 <dl class="test-defaults">
 <div><dt>{t("测试设置","Test settings")}</dt><dd>{t("本次补测默认导入 APK，开启影子模式和原生代码一致性，关闭 vfork。需要更改设置或从已安装应用双开的情况会单独标注。","For the new tests we imported APKs with Shadow Mode and native code consistency on and vfork off. Exceptions are marked by app.")}</dd></div>
 <div><dt>{t("新空间默认值","New space defaults")}</dt><dd>{t("影子模式和增强文件映射默认关闭。原生代码一致性随应用推荐，仅在影子模式下生效。","Shadow Mode and enhanced file mapping start off. Native code consistency follows app recommendations and requires Shadow Mode.")}</dd></div>
 </dl></section>"""

def condition_list(lang):
 t=lambda a,b:tx(lang,a,b)
 apps=DATA['apps']
 special=sorted((a for a in apps if 'conditions' in conditions(a)),key=lambda a:'off' not in conditions(a))
 off=sum('off' in conditions(a) for a in special)
 companion=[a for a in apps if 'companion' in conditions(a)]
 link=lambda a:f'<a href="#app-{e(a["package"])}">{e(a["name"])}</a>'
 html=f"""<section id="test-conditions" class="test-conditions">
 <h2>{t("按设备查看通过条件","Startup conditions by device")}</h2>
 <p>{t(f"三机通过的应用中，{len(special)} 款标注了设置、安装方式或权限，其中 {off} 款在部分设备上关闭了影子模式。另有 {len(companion)} 款使用伴随模式。",f"Among apps that passed on all three devices, {len(special)} list settings, installation or permission requirements. Of these, {off} ran with Shadow Mode off on at least one device. Another {len(companion)} used Companion Mode.")}</p>
 <details class="issue-group setup-group" id="setup-apps"><summary>{t("设置、安装方式与权限","Settings, installation and permissions")}<small>{len(special)} {t("款","apps")}</small></summary>
 <p>{t("“两项”指影子模式和原生代码一致性。关闭影子后，原生代码一致性不生效。“从已安装应用双开”指先在系统安装同版应用，再从 Orbit 创建分身。","“Both” refers to Shadow Mode and native code consistency. With Shadow Mode off, native consistency is inactive. For an installed clone, install the same version on the device first, then clone it in Orbit.")}</p>
 <div class="setup-head"><span>{t("应用","App")}</span>{''.join(f'<span>{t(*name)}</span>' for name in DEVICES.values())}</div>"""
 for a in special:
  row=version_record(a)
  html+=f'<div class="setup-row"><div>{link(a)}<small>{e(row["version"])}</small></div>'
  for key,name in DEVICES.items():
   labels=setup_labels(a,key,lang)
   if key in row.get('limits',{}).get('content',[]):
    labels.append(t('仅导航','Navigation only'))
   if key in row.get('limits',{}).get('security',[]):
    labels.append(t('安全提示可能阻止使用','Security warning may block use'))
   mode='on' if setup_info(a,key)['shadowMode'] else 'off'
   html+=f'<div><span class="setup-device">{t(*name)}</span><b class="mode-{mode}">{labels[0]}</b><small>{"<br>".join(labels[1:])}</small></div>'
  html+='</div>'
 html+=f"""</details><details class="issue-group setup-group" id="setup-companion"><summary>{t("伴随模式","Companion Mode")}<small>{len(companion)} {t("款","apps")}</small></summary>"""
 for key,name in DEVICES.items():
  group=[link(a) for a in companion if latest(a)[key]=='COMPANION_PASS']
  if group:
   html+=f'<div class="companion-row"><strong>{t(*name)}</strong><div>{t("、",", ").join(group)}</div></div>'
 html+=f"""</details>
 <p class="setup-scope">{t("以上列出实测通过的组合。部分记录未逐项核实开关。三机通过数包含按条件通过的应用，不能据此计算两项全开时的通过率。","These are tested combinations. Switch settings were not individually verified for every entry, so the total cannot be used as a pass rate with both switches on.")}</p>
 </section>"""
 for item in RETEST_DATA.get('supplemental',[]):
  html+=f'<p class="extra-link"><a href="#app-{e(item["package"])}">{e(item["name"])} · {t("用户反馈与历史报错","User report and previous issue")} ↓</a></p>'
 return html

def result_bucket(app):
 states={outcome(value) for value in latest(app).values()}
 return 'repair' if 'fail' in states else 'review' if 'review' in states else 'stable'

CHART = json.loads(phone_ranking.CHART.read_text())
CHART_ROWS = list(phone_ranking.join_chart(CHART, DATA['apps'], version, result_bucket))
RANKED = {row['package']: row for row in CHART_ROWS if row['tested']}

def issue_list(lang):
 t=lambda a,b:tx(lang,a,b)
 rows={'repair':[], 'review':[], 'stable':[]}
 counts=collections.Counter()
 for app in DATA['apps']:
  topics=issues(app)
  if not topics:
   continue
  counts.update(topics.keys())
  rows[result_bucket(app)].append((app,topics))

 rows['repair'].sort(key=lambda row: -sum(outcome(v)=='fail' for v in latest(row[0]).values()))
 tabs=[('all',t('全部','All'),sum(map(len,rows.values())))]
 tabs.extend((key,t(*label),counts[key]) for key,label in ISSUE_GROUPS.items() if counts[key])
 failed=len(rows['repair'])
 limited=len(rows['stable'])
 html=f"""<section id="startup-retest" class="issues-section">
 <h2>{t('兼容问题分类','Compatibility issues')}</h2>
 <p class="issue-scope">{t(f'{failed} 款至少有一台设备未通过，{len(rows["review"])} 款还需补测。另有 {limited} 款启动通过但有限制。',f'{failed} apps have issues on at least one device. {len(rows["review"])} need more testing. Another {limited} open on all three devices with limitations.')}</p>
 <nav class="issue-filters" aria-label="{t('按问题类型筛选','Filter by issue')}">"""
 for key,label,count in tabs:
  current=' aria-current="true"' if key=='all' else ''
  html+=f'<a href="#issue-{key}" id="issue-{key}" data-topic="{key}"{current}>{e(label)}<b>{count}</b></a>'
 html+=f'</nav><p id="issue-no-failures" class="issue-note" hidden>{t("此分类中的应用均已在所列条件下通过三机启动测试。","All apps in this category passed startup on all three devices under the listed conditions.")}</p>'
 titles={'repair':t('有设备未通过','Failed on at least one device'),
         'review':t('待复核','Awaiting retest'),
         'stable':t('已通过但有限制','Passed with limitations')}
 for bucket,items in rows.items():
  if not items:
   continue
  color={'repair':'fail','review':'review','stable':'pass'}[bucket]
  html+=f'<section class="issue-section" id="issues-{bucket}"><h3>{titles[bucket]} <span class="result-pill result-{color}"><b>{len(items)}</b>{t(" 款"," apps")}</span></h3>'
  html+='<ul class="issue-rows">'
  for app,topics in items:
   package=e(app['package'])
   version_name=e(version(app)[0])
   html+=f"""<li data-topics="{' '.join(topics)}"><a class="issue-app" href="#app-{package}">
   <img src="{e(app['icon'])}" loading="lazy" width="36" height="36" alt=""><span>{e(app['name'])}<small>{version_name}</small></span></a>
   <div class="issue-devices">"""
   if bucket=='stable':
    for key,devices in topics.items():
     label=t(*ISSUE_GROUPS[key])
     names=t('三台设备','All three') if set(devices)==set(DEVICES) else ' · '.join(t(*DEVICES[k]) for k in DEVICES if k in devices)
     html+=f'<span data-limit="{key}">{e(label)}<small>{e(names)}</small></span>'
   else:
    for key,value in latest(app).items():
     if outcome(value)!='pass':
      suffix = t(' · 待核',' · Retest') if bucket=='repair' and outcome(value)=='review' else ''
      html+=f'<span class="result-pill result-{outcome(value)}">{t(*DEVICES[key])}{suffix}</span>'
   html+=f'</div><p class="issue-note">{e(note(app,lang))}</p></li>'
  html+='</ul>'
  if len(items)>5:
   more={'repair':t('查看更多问题','Show more issues'), 'review':t('查看更多待复核应用','Show more apps to retest'), 'stable':t('查看更多限制','Show more limitations')}
   button_id='issue-expand' if bucket=='stable' else f'issue-expand-{bucket}'
   html+=f'<div class="catalog-actions"><button type="button" class="button primary" data-issue-expand id="{button_id}" hidden>{more[bucket]} <span aria-hidden="true">↓</span></button></div>'
  html+='</section>'
 return html+'</section>'

def supplemental_records(lang):
 t=lambda a,b:tx(lang,a,b)
 labels={
  'early_exit':('fail',t('启动后退出','Exited at startup')),
  'no_record':('review',t('无同版记录','No record')),
  'login_observed':('observed',t('曾到登录选择页','Sign-in screen seen'))
 }
 records=[]
 for entry in RETEST_DATA.get('supplemental',[]):
  history=entry['history']
  installed=entry['installed']
  words=' '.join([entry['name'],entry['package'],*entry['alias'],history['version'],history['versionCode'],installed['version'],installed['versionCode']])
  devices=''
  current=''
  for key,value in DEVICES.items():
   state=installed['clones'][key]
   badge,caption={
    'installed_only':('observed',t('已安装，未验证','Installed, untested')),
    'risk_warning_observed':('review',t('设备风险提示','Device warning'))
   }[state]
   current+=f'<div><dt>{e(t(*value))}</dt><dd><span class="result-pill result-{badge}">{caption}</span></dd></div>'
   kind,label=labels[history['results'][key]]
   devices+=f'<div><dt>{e(t(*value))}</dt><dd><span class="result-pill result-{kind}">{label}</span></dd></div>'
  records.append(f"""<details class="issue-group extra-record" id="app-{e(entry['package'])}" data-keywords="{e(words)}">
   <summary><span>{e(entry['name'])} · {e(entry['alias'][0])}</span><small>{t("专项记录 · 不计入三机统计","Separate record · not counted")}</small></summary>
   <div class="extra-body"><code>{e(entry['package'])}</code>
   <p><strong>{t("Orbit 分身","Orbit clones")} · {e(installed['version'])}（{e(installed['versionCode'])}）</strong>　{e(installed['date'])}</p>
   <dl class="clone-results">{current}</dl>
   <p>{e(t(*installed['note']))}</p>
   <p>{e(t(*installed['control']))}</p>
   <p class="extra-feedback">{e(t(*entry['report']['note']))}</p>
   <p><strong>{t("历史实测","Earlier tests")} · {e(history['version'])} · {e(history['versionCode'])}</strong>　{e(history['date'])} · Orbit {e(history['hostBuild'])}</p>
   <dl>{devices}</dl><p>{e(t(*entry['note']))}</p></div>
  </details>""")
 return ''.join(records)

LAYOUTS = {a['package']: tablet.classify(a['package'], version(a), latest(a)['pad'], outcome(latest(a)['pad']))
           for a in DATA['apps']}


def appendix(lang):
 t=lambda a,b:tx(lang,a,b)
 passed, failed = totals()
 title=t("应用兼容性","App compatibility")
 labels={'pass':t("通过","Passed"),'fail':t("未通过","Failed"),'review':t("待复核","Needs review")}
 pending=len(DATA['apps'])-passed-failed
 summary=f'<a href="#issues-repair" class="result-pill result-fail">{failed} {t("款有问题","with issues")}</a>'
 if pending:
  summary+=f'<a href="#issues-review" class="result-pill result-review">{pending} {t("款待复核","to retest")}</a>'
 review_option=f'<option value="review">{t("待复核","Needs review")}</option>' if pending else ""
 reasons={'exit':t('退出','Exited'),'warning':t('多开提醒','Warning'),'stuck':t('启动页卡住','Stuck'),
          'COMPANION_PASS':t('伴随通过','Companion OK'),'anr':t("无响应","ANR"),'permission':t("权限受限","Permission"),
          'unstable':t("不稳定","Unstable"),'clone':t("双开通过","Clone OK"),
          'authorized':t("授权通过","With permission"),
          'configured':t("按设置通过","With settings"),
          'default':t("默认通过","Default OK"),'version_pending':t("待复测","Untested")}
 s=f"""<!doctype html><html lang="{t("zh-CN","en")}"><head><meta charset="utf-8">
 <meta name="viewport" content="width=device-width,initial-scale=1">
 <script src="assets/locale.js"></script><title>Orbit · {title}</title>
 <link rel="icon" href="assets/favicon.svg"><link rel="stylesheet" href="assets/style.css"><link rel="stylesheet" href="assets/refresh.css">
 <link rel="stylesheet" href="assets/compatibility.css?v=20261219-fit">
 <script defer src="assets/compatibility.js?v=20261219-fit"></script></head><body>
 {site_header(lang,"compatibility")}<main class="compat-results">
 <div class="results-intro"><h1>{title}</h1><p>{t(f"更新于 {UPDATED.isoformat()} · 按实测版本统计，包含 Orbit 测试版。",f"Updated {UPDATED:%B} {UPDATED.day}, {UPDATED.year} · Results for the listed app versions include recent Orbit candidate builds.")}</p>
 <p>{t("完成必要的隐私确认后，能稳定停留在首页、登录页、新手问卷或家长确认页，即为启动通过。具体功能可能仍有限制。","We accept the privacy prompt if shown. A stable home, sign-in, onboarding questionnaire or parental confirmation screen counts as a pass. Other features may still have limits.")}</p></div>
 <div class="results-totals"><div><strong>{passed}<small> / {len(DATA['apps'])}</small></strong>{t("三机启动通过","Passed on all three")} · {passed/len(DATA['apps']):.2%}</div>
 <div class="result-summary">{summary}</div>
 <div class="results-links"><a class="text-link" href="#phone-top100">{t("手机榜 Top 100","Phone Top 100")}</a><a class="text-link" href="#test-conditions">{t("查通过条件","Check settings")}</a><a class="text-link" href="#app-catalog">{t("查应用","Find an app")}</a><a class="text-link" href="#startup-retest">{t("看问题分类","Browse issues")} <span aria-hidden="true">↓</span></a></div></div>
 <section id="app-catalog"><div class="matrix-heading"><h2>{t("三机兼容矩阵","Device matrix")}</h2>
 <a class="text-link" href="data/app-matrix.csv" download>{t("下载完整矩阵","Download matrix")} ↓</a></div>
 {tablet.overview(LAYOUTS,lang)}
 <div class="catalog-controls"><label>{t("应用名或包名","App name or package")}<input type="search" id="app-search" placeholder="{t('搜索应用名或包名','Search by app or package')}"></label>
 <label>{t("结果","Result")}<select id="app-status"><option value="">{t("全部","All")}</option>
 <option value="ranked">{t("手机榜 Top 100","Phone Top 100")}</option><option value="stable">{t("三机通过","Passed on all three")}</option><option value="repair">{t("有未通过设备","Failed on at least one device")}</option>
 <option value="conditions">{t("设置、安装或权限","Settings, install or permission")}</option>
 <option value="off">{t("关闭影子通过","Passed with Shadow off")}</option>
 <option value="companion">{t("伴随模式通过","Companion Mode")}</option>
 <option value="supplemental">{t("专项记录","Separate records")}</option>
 {review_option}</select></label>{tablet.controls(LAYOUTS,lang)}
 <label>{t("大屏适配","Large-screen fit")}<select id="large-screen">
 <option value="">{t("全部","All")}</option><option value="true">{tablet.fit_label(True,lang)}</option>
 <option value="false">{tablet.fit_label(False,lang)}</option></select></label></div>
 <p id="catalog-count" aria-live="polite"></p><div class="results-grid">
 <div class="matrix-columns" aria-hidden="true"><span>{t('应用与版本','App and version')}</span>
 {''.join(f'<span>{t(*name)}</span>' for name in DEVICES.values())}
 <span>{t('平板显示','Tablet display')}</span><span>{t('大屏适配','Large-screen fit')}</span></div>"""
 for app in DATA['apps']:
  results=latest(app)
  bucket=result_bucket(app)
  layout=LAYOUTS[app['package']]
  adapted=tablet.adapted(app['package'])
  ver,code=version(app)
  chart=RANKED.get(app['package'])
  keywords=' '.join((app['name'],app['package'],app.get('alias',''),ver,code,chart['name'] if chart else ''))
  badge=f'<span class="chart-badge">{t("手机榜","Phone")} #{chart["rank"]}</span>' if chart else ""
  s+=f"""<article class="compat-app result-card" tabindex="-1" id="app-{e(app['package'])}" data-keywords="{e(keywords)}" data-bucket="{bucket}" data-layout="{layout}" data-large-screen="{str(adapted).lower()}" data-normal="{int(layout in tablet.NORMAL)}" data-ranked="{1 if chart else 0}" data-conditions="{' '.join(conditions(app))}">
  <div class="result-card-head"><img src="{e(app['icon'])}" width="40" height="40" loading="lazy" alt=""><div><h3>{e(app['name'])}{badge}</h3>
  <small>{e(ver)} · {e(code)}</small><code>{e(app['package'])}</code></div></div><dl>"""
  for key, device in DEVICES.items():
   state=results[key]
   kind=outcome(state)
   label=reasons.get(state,labels[kind])
   if kind=='pass' and key in version_record(app).get('limits',{}).get('content',[]):
    label=t('仅启动通过','Startup only')
   if kind=='pass' and key in version_record(app).get('limits',{}).get('security',[]):
    label=t('仅启动通过','Startup only')
   setup=setup_labels(app,key,lang)
   config=''.join(f'<span class="result-setting">{e(item)}</span>' for item in setup)
   s+=f'<div><dt>{t(*device)}</dt><dd><span class="result-pill result-{kind}">{label}</span>{config}</dd></div>'
  s+=f'''</dl><div class="pad-cell"><span class="pad-caption">{t('平板显示','Tablet display')}</span>
  <div>{tablet.format_cell(layout,lang)}</div></div>
  <div class="fit-cell"><span class="pad-caption">{t('大屏适配','Large-screen fit')}</span>
  <strong>{tablet.fit_label(adapted,lang)}</strong></div>'''
  if detail:=note(app,lang):
   s+=f'<p class="result-note">{e(detail)}</p>'
  s+='</article>'
 s+=f'</div><div class="catalog-actions"><button type="button" id="catalog-expand" class="button primary" hidden>{t("查看更多应用","Show more apps")} <span aria-hidden="true">↓</span></button></div>{supplemental_records(lang)}</section>'
 s+=issue_list(lang)+test_environment(lang)+condition_list(lang)+phone_ranking.section(lang, CHART, CHART_ROWS)
 s+=f'<p id="native-checklist"><a href="data/native-checks.json">{t("原生检测清单","Native check data")} ↗</a></p></main></body></html>'
 return s

if __name__=='__main__':
 captions = {'pass': '通过', 'fail': '未通过', 'review': '待复核'}
 specifics = {'exit': '退出', 'unstable': '不稳定', 'warning': '多开提醒', 'anr': '无响应', 'stuck': '停在启动页', 'clone': '双开通过', 'configured': '按设置通过', 'authorized': '授权通过', 'COMPANION_PASS': '伴随模式通过'}
 def device_caption(state):
  return specifics.get(state, captions[outcome(state)])
 details = {app['package']: [*(device_caption(latest(app)[k]) for k in DEVICES), note(app, 'zh')]
            for app in DATA['apps']}
 tablet.export(DATA['apps'], version, LAYOUTS, details)
 phone_ranking.export(CHART, CHART_ROWS, details)
 for lang in ('zh','en'):
  (ROOT/report_link(lang)).write_text(appendix(lang))
 print('Built compatibility reports')
