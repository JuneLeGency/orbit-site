"""Public capability families, curated from Orbit's capability-channel matrix (2026-12-16).
Columns in each row follow the channel order below. Y=available, P=partial,
N=no direct interface, U=not established in the inventory. Evidence is row-scoped.
"""
CHANNELS = {
    "fn": ("Agent 函数", "Agent functions"), "aidl": ("签名 AIDL", "Signed AIDL"),
    "http": ("MCP HTTP", "MCP HTTP"), "stdio": ("MCP stdio", "MCP stdio"),
    "device": ("设备 CLI", "Device CLI"), "socket": ("本地 Socket", "Local socket"),
    "adb": ("电脑 CLI / ADB", "Host CLI / ADB"), "appf": ("AppFunctions", "AppFunctions"),
    "shell": ("内置 Shell", "Agent shell"), "desktop": ("Desktop MCP", "Desktop MCP"),
}
RUNTIME = ("fn", "shell", "aidl", "http", "stdio", "device", "socket", "adb", "appf")
CONNECT = ("fn", "shell", "http", "stdio", "desktop", "adb")
# zh, en, support, example identifiers, Chinese and English scope/evidence
RUNTIME_ROWS = [
 ("能力发现与空间列表","Capabilities & space inventory","YYYYYYYPY","runtime.capabilities · users","列表包含空间内的安装数量。桌面可经 agent-call 查询完整能力。","Spaces report their installed app count. The host CLI can request full capabilities via agent-call."),
 ("应用搜索、分页与状态","App search, paging & status","YYYYYYYYY","orbit_app apps / status / inspect · agent-apps · agent-inspect · agent-status · agent_app_inspect · inspectApp","真机验证分页、偏移与安装状态。桌面高级查询经 Socket。","Device checks covered paging, offsets and installation state. Advanced host queries use the socket."),
 ('跨空间 App 实例搜索', 'Cross-space app instance search', 'YYYYYYYYY', 'search_apps · agent_apps_search · searchApps · orbit-app --json · --virtual-only', '支持应用名、包名和片段。五条外部通道验证了混合域、仅虚拟、分页与无匹配。真实内置 Shell 也验证了按游标翻页及物理权限关闭时的部分结果。', 'Search by name, package or substring. Five routes verified mixed-domain and virtual-only results, pagination, and no matches. The built-in shell also verified cursor pagination and partial results when physical access is denied.'),
 ("创建与删除空间","Create & delete spaces","NNYYYYYYY","create-user · delete-user","设备 CLI、Socket 和两条 MCP 路径实测创建与删除。错误参数拒绝后独立核对空间列表。","Device CLI, Socket and both MCP routes created and deleted a test space. An independent inventory confirmed that rejected requests left spaces intact."),
 ('克隆手机应用到指定空间', 'Clone a phone app into a space', 'YYYYYYYYY', 'orbit_app clone · startrek-orbit-app --json · agent_app_clone · cloneApp · installClone · runtime.apps.clone · clone · agent-clone', '指定已安装的手机应用包名和目标空间。克隆后可用 status 核对该空间的安装状态。', 'Choose an installed phone package and a destination space. Check status in that space after cloning.'),
 ('从文件安装或更新 APK', 'Install or update from APK files', 'YYYNNYYYN', 'orbit_app install_apk · apk_path · split_paths · installApkFiles · install-apk · install-apk-set · runtime.apps.installApk', '内置 Agent 和 Shell 读取当前会话内的 APK。单包用 apk_path，分包另传 split_paths。更新会影响共享同包代码的空间。', 'The agent and shell read APKs from the current conversation. Use apk_path for the base and split_paths for optional splits. An update can affect other spaces sharing the same package code.'),
 ('从授权 URI 安装 APK 和分包', 'Install APKs and splits from granted URIs', 'YYYYYYYYY', 'orbit_app install_apk · base_uri · split_uris · agent_app_install_uri · installApk · installApkSet · installApkUris · runtime.apps.installUri · install-apk-uri · agent-install-apk-uri', '使用 Android content:// 地址，确保 Orbit 可读取每个文件。指定预期包名。已实测完整授权和拒绝未授权请求。', 'Supply Android content:// URIs readable by Orbit and specify the expected package. Both granted and denied requests were tested.'),
 ('卸载指定空间的分身', 'Uninstall an app from one space', 'YYYYYYYYY', 'orbit_app uninstall · agent_app_uninstall · uninstallApp · runtime.apps.uninstall · uninstall · agent-uninstall', '只移除所选空间的分身及其数据，保留手机上的原应用。内置 Agent 和 Shell 需要明确确认。可用 wait_for_state 等待 not_installed。', 'Removes the selected copy and its data. The phone app stays installed. The agent and shell require confirmation. Use wait_for_state with not_installed to check removal.'),
 ('清除分身应用数据', 'Clear a virtual app’s data', 'YYYYYYYYY', 'orbit_app clear_data · agent_app_clear_data · clearAppData · runtime.apps.clearData · clear-data · agent-clear-data', '清空该空间中的应用数据并保留安装。内置 Agent 和 Shell 收到用户确认后传 confirmed=true。', 'Clears the selected copy’s data and keeps the app installed. Pass confirmed=true in the agent or shell only with the user’s approval.'),
 ('启动、停止、重启与等待', 'Launch, stop, restart and wait', 'YYYYYYYYY', 'orbit_app launch / stop / restart / wait_for_state · agent_app_wait · waitForAppState · agent-launch · agent-stop · agent-restart · agent-wait', '可等待已安装、未安装、运行中或已停止。超时上限为 30 秒。启动和重启遵循当前显示策略。', 'Wait up to 30 seconds for installed, not_installed, running or stopped. Launch and restart follow the active display policy.'),
 ('显示状态与主屏接管', 'Display state & handoff', 'PPYYYYYYY', 'agent-display-context · check-channels --display-context · takeover · resume-ai', '五路核对前台、画中画和独立虚拟显示。平板在悬浮权限关闭时完成 Activity 接管与返还，实际获焦后才确认成功。系统阻止拉起后的超时回退仍待真机反例。', 'Five routes agreed on foreground, PiP and isolated displays. The tablet verified Activity takeover and return with overlay permission off, with success confirmed by window focus. Timeout recovery after a blocked launch still needs a device test.'),
 ("界面树、截图与元素标注","UI tree, screenshots & SoM","YYYYYYYYY","openArtifact · resources/read · readUiArtifact","五条通道读取同一快照的三类工件，字节摘要一致。API 36 AppFunctions 真机分块读取通过。","Five routes returned matching digests for all three artifacts of one snapshot. Chunked AppFunctions reads passed on API 36 hardware."),
 ("精确查找控件","Exact element lookup","YYYYYYYYY","agent-find · agent_ui_find · findUi","同名按钮返回两个候选；会话过期时拒绝。五条外部通道及 AIDL 有真机记录。","Duplicate labels returned two candidates; stale sessions were rejected. Verified on five external routes and AIDL."),
 ("点击、输入、滚动与返回","Click, type, scroll & navigate","YYYYYYYYY","agent-ui-click · submit_ime · actUiGuarded","原生画中画下五路验证坐标点击、滑动和文本读回。前台实际键盘与公布提交动作的 PiP 编辑器各有五路回调。","Five routes verified coordinate taps, swipes and text readback in native PiP. All five also triggered editor callbacks with a visible foreground keyboard and in a PiP editor that exposes submission."),
 ('执行追踪', 'Execution diagnostics', 'PUNYYYYYN', 'diagnostics.recent · agent-diagnostics-recent · check-diagnostics-channels', '按 trace ID 五路对照单条、多条与无匹配。评测只保存脱敏标记、计数和摘要。当前候选五路均拒绝越界过滤参数。', 'Five routes agreed on single, multiple and empty trace matches. The checker stores a redaction flag, count and digest. All five reject out-of-range filters on the current candidate.'),
 ("分身进程内存","Virtual process memory","PUNYYPNYN","orbit_agent.sh memory","独立插件经 MCP 或专用 CLI 提供 24 项操作，范围限于获准的分身进程。","The separate plugin exposes 24 operations via MCP or its dedicated CLI, scoped to authorized guest processes."),
 ("实体 App 观察与操作","Physical app inspection & control","YYNNNNNPN","orbit_app · android-a11y-cli","需要单独的主屏授权。Debug 会话入口可调用实体工具。真机已验证跨屏采集。","Main-screen access has separate consent. Debug sessions can call physical tools. Cross-screen collection was device-tested."),
 ("运行、界面与显示设置","Runtime, UI & display settings","PPPPPPPYP","agent-runtime-set · agent-display-set","桌面能读写开关；其他入口以查询为主。测试覆盖通道单独停用与恢复。","The host CLI reads and writes switches. Other routes mainly query them. Device tests cover disabling and restoring individual routes."),
 ('分身应用可见性策略', 'Virtual app visibility policy', 'NNNNNNNYN', 'package-query-policy · space-package-query-policy · app-package-query-policy', '宿主 CLI 可按全局、空间和分身读写。小米平板冷启动探针验证三种策略来源开关及空间隔离。', 'Host CLI reads and writes global, per-space and per-app policies. Cold launches on a Xiaomi tablet verified three policy sources and isolation between spaces.'),
 ("宿主设置、模型与草稿","Host settings, models & drafts","PUNNNNNPN","host-open · host-model-default-set · host-draft-model","桌面具备设置页直达、默认模型组选择和清空，以及指定草稿操作。","The host CLI opens settings, sets or clears default model groups and operates on targeted drafts."),
 ("宿主连接状态与 Agent 策略","Host connection status & agent policies","NNNNNNNYN","host-connections · host-connection-policy-set","CLI 公布 20 个可写连接策略键和三个等级。签名包逐键验证当前值回执，并切换、恢复 NFC 读取策略。Android 权限及凭据仍经各自设置管理。","The CLI lists 20 writable connection policy keys and three levels. A signed build checked current-value receipts for every key and changed and restored the NFC read policy. Android permissions and credentials use their respective settings."),
]
CONNECT_ROWS = [
 ("SIM 与本机号码","SIMs & device phone number","YYNNNN","phone_connection · android-phone","单活动 SIM 已真机核对。多活动 SIM 和系统无号码场景待验。","Single active SIM verified on device. Multiple active SIMs and unavailable numbers remain pending."),
 ("短信与蜂窝电话","SMS & cellular calls","YYNNNN","phone_connection · android-sms · android-phone","运营商短信和真实电话接听、保持、恢复、挂断已有记录。线路切换、锁屏和双通话待验。","Carrier SMS and real call answer, hold, resume and hang-up were tested. Line switching, lock screen and concurrent calls remain pending."),
 ("实体验证码填充","Physical OTP autofill","YYNNNN","sms_otp · android-sms-otp","按次确认，真实运营商测试短信已填入目标字段，模型只读填充状态。","Single-use confirmation. A carrier test SMS filled the intended field; the model received fill status."),
 ("分身验证码与登录","Virtual OTP & login","YNNNNN","virtual_sms_code · virtual_sms_login","合成分身已完成等待、填入和读回。钉钉真实登录仍需账号完成额外认证。","A virtual fixture completed wait, fill and readback. Real DingTalk sign-in requires additional account verification."),
 ("最近使用的应用","Recent app usage","YYNNNN","app_usage · android-app-usage","真机读回最近使用记录，需系统使用情况访问权。","Recent usage was read on-device with Android usage access."),
 ("通知历史与触发","Notification history & triggers","PYNNNP","android-notification · host-connections","Shell 可按授权来源查询。ADB 可检查监听连接状态。原始记录与模型视图分层。","Shell queries authorized sources. ADB can inspect listener state. Raw history and model projections are kept separate."),
 ("日历批量与事件触发","Calendar batches & triggers","PYNNNP","android-calendar · host-schedule-status","真机验证原子批量写入与应用冷启动触发；整机重启后仍待验。","Atomic writes and cold app start triggers were tested. Device reboot recovery remains pending."),
 ("本地提醒","Local reminders","YYNNNP","local_reminders · android-reminders","真机改期后按新时间投递，归档对照保持静默；桌面仅查询计划状态。","Rescheduled reminders fired at the new time; archived controls stayed silent. The host can inspect scheduler state."),
 ("健康数据","Health data","PYNNNN","android-health","Health Connect 在真机夹具中验证来源过滤、聚合与空结果。","A Health Connect device fixture verified source filtering, aggregation and empty results."),
 ("智能家居","Smart home","YYNNNN","smart_home · android-home","Home Assistant 回环端点已实测读写，实际家居服务与设备待验。","Read/write tested against a loopback Home Assistant endpoint. Physical home devices remain pending."),
 ("低功耗蓝牙","Bluetooth LE","YYNNNN","bluetooth · android-bluetooth","已用真实外设读写，并验证撤回授权后的行为。","Read/write tested with a physical peripheral, including revocation."),
 ("NFC 标签","NFC tags","YYNNNN","nfc_tag · android-nfc","设备已验证读卡窗口退出。实体 NDEF 标签读写待验。","Reader-window dismissal was verified on-device. Physical NDEF tag read/write remains pending."),
 ("通讯录、位置与相册","Contacts, location & photos","PYNNNN","android-contacts · android-location · android-photos","通过系统权限和内置 Shell 访问。本行记录入口，具体操作的授权各自生效。","Access uses Android permissions and the agent shell. Individual operations have their own authorization."),
 ("网页附件上传","Browser attachment upload","YPNNNU","browser_use · upload_file","真机验证受批准字段的附件上传、接收端字节一致及字段被替换时的拒绝。Shell 仅覆盖部分浏览器操作。","Device tests verified approved uploads, byte-for-byte receipt and rejection after field replacement. Shell covers a subset of browser actions."),
 ("文件与会话记忆","Files & conversation memory","YPNNNU","file_read · file_write","文件和记忆工具受会话边界约束；Shell 暴露部分会话能力。","File and memory tools are scoped to the conversation. The shell exposes part of the session interface."),
 ("电脑派发任务","Desktop task dispatch","UUNNYY","orbit_desktop_submit","电脑 CLI 与独立 Desktop MCP 可提交任务、读回回执。授权 ADB 与配对 TLS 连接已有真机记录。","The desktop CLI and dedicated Desktop MCP submit jobs and read receipts. Authorized ADB and paired TLS were verified on-device."),
 ("AI 通话与 VoIP","AI calls & VoIP","UUNNNP","voip-preflight · voip-status · voip-stop","设置页按空间和应用授权。桌面可查状态及停止 AI 会话。合成来电已验证，真实钉钉对端听音待验。","Settings bind consent to an app and space. The host can inspect and stop AI sessions. Synthetic calls passed; real DingTalk peer audio is pending."),
 ("剪贴板与设备信息","Clipboard & device information","PYUUUN","android-clipboard · android-device","设备端已注册原生命令，Agent 可在获准的会话中通过 Shell 调用。","Registered native commands can be called from the shell of an authorized agent session."),
 ("闹钟与计划任务","Alarms & scheduled tasks","PYUUUP","android-alarm · startrek-scheduled · host-schedule-status","Shell 管理计划任务；桌面可读取授权与调度状态。","The shell manages scheduled tasks. The host can inspect authorization and scheduling state."),
 ("语音合成、识别与播放","Speech synthesis, recognition & playback","PYUUUU","android-speak · android-speech · android-player","这些原生入口在手机内执行，实际可用操作取决于权限和已配置的服务。","Native commands run on the phone. Operations depend on permissions and configured services."),
 ("天气与系统打开操作","Weather & Android open actions","PYUUUU","android-weather · android-open","内置 Shell 已注册天气和系统打开命令。","Weather and Android open commands are registered in the agent shell."),
 ("会话配置与模型调用","Session configuration & model calls","PYUUUP","startrek-config · startrek-model-use · startrek-sessions-cli","本机命令可操作会话配置；ADB 提供模型路由读回及指定草稿操作。","Local commands access session configuration. ADB exposes routing readback and targeted draft operations."),
 ("无障碍与 Shizuku","Accessibility & Shizuku","PYUUUP","android-a11y-cli · android-shizuku-cli","依赖各自的系统授权与服务状态。桌面可检查实体屏幕就绪状态。","Requires the corresponding Android permissions and services. The host can inspect physical-screen readiness."),

]

# Level refers to the particular example in the scope note, not every cell.
LEVELS = {
    "contract": ("接口已定义", "Interface documented"),
    "emulator": ("模拟器验证", "Emulator tested"),
    "device": ("真机验证", "Device tested"),
    "live": ("真实业务验证", "Live flow tested"),
}
ROW_LEVEL = {
    "Apps & host": ["device"] * 4 + ["emulator"] * 5 + ["device"] * 12,
    "System & session connectors": [
        "device", "live", "live", "device", "device", "device", "device", "device",
        "device", "device", "device", "device", "contract", "live", "contract", "live", "device",
        "contract", "device", "contract", "contract", "contract", "device",
    ],
}
