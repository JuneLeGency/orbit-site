"""Render the public bilingual guide from the verified Android display presets."""
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# slug, names, descriptions, requirements
MODES = [
 ("foreground", "前台直开", "Foreground", "应用占用主屏，可直接操作，返回后继续与助手对话。", "The app occupies the main screen for direct interaction. Return to the agent to continue the conversation.", "普通分身启动，无额外展示权限。", "Ordinary clone launch; no additional presentation permission."),
 ("guest-pip", "应用原生画中画", "Guest activity in PiP", "系统将分身 Activity 缩为小窗。兼容性受应用的 Activity 和系统 PiP 行为影响。", "Android pins the guest activity. Behavior depends on the activity and the device’s PiP implementation.", "Android 8+、系统支持且允许 Orbit 使用画中画。", "Android 8+ with system picture-in-picture available and allowed for Orbit."),
 ("background", "独立后台屏", "Background display", "应用运行在独立显示屏。主屏保留给助手，Agent 可读取应用界面并操作。", "The app runs on a separate display. The agent keeps the main screen and can observe and operate the app.", "Android 8+，可信显示权限或已授权且就绪的显示服务（例如 Shizuku）。", "Android 8+ and a trusted-display grant or an authorized, ready display provider such as Shizuku."),
 ("canvas-pip", "固定画布 · 系统画中画", "Fixed canvas · system PiP", "应用保留自己的画布，系统 PiP 承载预览。拉伸小窗不会改变应用布局。", "The guest keeps its canvas. System PiP carries the preview, so resizing the window preserves the guest layout.", "可信显示服务，以及系统画中画支持与授权。", "Trusted display provider and system PiP support and permission."),
 ("overlay-smooth", "悬浮窗 · 平滑接管", "Floating window · canvas takeover", "预览可拖动。接管时放大同一块画布，用完可以交还助手。", "Drag the preview or enlarge the same canvas to take control. Hand control back to the agent when finished.", "可信显示服务和“显示在其他应用上层”；手动输入需要服务支持定向输入。", "Trusted display provider and display-over-other-apps permission. Manual control requires display-scoped input support."),
 ("overlay-native", "悬浮窗 · 原生任务接管", "Floating window · native task takeover", "从浮动预览接管时，将实际任务交回主屏。应用可能根据新的窗口尺寸重新布局。", "Taking over moves the actual task to the main screen. The app may reflow for its new window size.", "可信显示服务和悬浮窗权限；原生接管还需要服务支持任务迁移。", "Trusted display provider and overlay permission. Native takeover also requires task-move support."),
 ("mirror", "实验室 · 窗口镜像", "Lab · window mirror", "浮层镜像仍在前台的源窗口，应用离开可见状态时能力受限。", "An overlay mirrors the visible source window. Availability changes when the source leaves the foreground.", "Android 12+、悬浮窗权限，且源窗口可被镜像。", "Android 12+, overlay permission, and a source window eligible for mirroring."),
 ("windowless", "实验室 · 无窗口视图", "Lab · windowless view", "把兼容的应用视图放进独立浮层。复杂窗口和跨 Activity 切换需逐应用验证。", "A compatible guest view is presented in an overlay. Complex windows and activity transitions need app-specific checks.", "Android 11+、悬浮窗权限，应用与系统支持无窗口视图。", "Android 11+, overlay permission, and guest and system support for a windowless view."),
]
STEPS = [
 ("companion", "伴随", "Side by side", "助手在左，应用以 9∶16 竖屏画布显示在右侧。", "The agent stays on the left and the app uses a 9:16 portrait canvas on the right."),
 ("companion-full", "全屏", "Full screen", "放大同一块应用画布，保留竖屏比例和当前页面。", "Enlarge the same app canvas while preserving its aspect ratio and current page."),
 ("companion-float", "悬浮", "Floating", "收起右侧面板，让应用预览悬浮在助手上方。", "Collapse the side pane and float its live preview over the agent."),
 ("companion-float-back", "返回伴随", "Return", "从助手界面返回并排布局，继续操作同一应用。", "Return from the agent to the split layout and continue with the same app."),
]


def render(en=False):
    def t(zh, eng): return eng if en else zh
    suf = ".en.html" if en else ".html"
    title = t("应用展示模式", "App display modes")
    link = lambda slug: "assets/display-modes/" + slug + ".webp"
    steps = []
    for idx,(slug,zh,eng,cz,ce) in enumerate(STEPS):
        steps.append(f'<figure id="{slug}"><a href="{link(slug)}"><img src="{link(slug)}" alt="{escape(t(cz,ce))}" width="1440" height="960" loading="{"lazy" if idx else "eager"}"></a><figcaption><strong>{t(zh,eng)}</strong> {t(cz,ce)}</figcaption></figure>')
    tabs = ''.join(f'<button type="button" data-target="{slug}">{t(z,e)}</button>' for slug,z,e,_,_ in STEPS)
    cards=[]
    for slug,zh,eng,cz,ce,pz,pe in MODES:
        name=t(zh,eng)
        extra = ""
        if slug in ("overlay-native", "overlay-smooth"):
            extra = f'<p><a href="{link(slug+"-takeover")}">{t("查看接管后的实拍","View takeover capture")} ↗</a></p>'
        cards.append(f'<article><a class="shot" href="{link(slug)}"><img src="{link(slug)}" alt="{escape(name)}" width="432" height="960" loading="lazy"></a><div><h3>{name}</h3><p>{t(cz,ce)}</p><h4>{t("所需权限与条件","Permissions & requirements")}</h4><p>{t(pz,pe)}</p>{extra}</div></article>')
    intro=t("同一个应用，可以交给助手在后台操作，也可以放回手边接管。这里展示平板伴随布局，以及手机上的正式与实验室模式。","Keep an app on a background display, take it over, or work with it beside the agent. Explore the tablet layout and the standard and lab modes on a phone.")
    return f'''<!doctype html><html lang="{t("zh-CN","en")}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} · Orbit</title><meta name="description" content="{intro}"><link rel="icon" href="assets/favicon.svg"><link rel="alternate" hreflang="zh-CN" href="display-modes.html?lang=zh"><link rel="alternate" hreflang="en" href="display-modes.en.html?lang=en"><script src="assets/locale.js?v=20261202-displays"></script><link rel="stylesheet" href="assets/display-modes.css"><script defer src="assets/display-modes.js"></script></head><body>
<header><a class="brand" href="index{suf}"><img src="assets/favicon.svg" alt="">Orbit</a><nav><a href="capabilities{suf}">{t("能力矩阵","Capability matrix")}</a> · <a href="display-modes.html?lang=zh" data-language="zh">中文</a> / <a href="display-modes.en.html?lang=en" data-language="en">EN</a></nav></header>
<main><h1>{title}</h1><p class="lead">{intro}</p>
<section><h2>{t("伴随工作区","Companion workspace")}</h2><p>{t("在 Agent 虚拟应用展示设置中选择「伴随工作区」。需要已就绪的可信显示服务和打开的助手对话。可用窗口宽度达到 600dp 时左右并排，窄窗口上下排列。右侧使用实时应用画布；接管后可触控，交还后由 Agent 继续操作。仅切到悬浮窗时需要额外开启悬浮窗权限。","Choose Companion workspace in the agent’s virtual app display settings. It requires a ready trusted display provider and an open chat. Windows at least 600dp wide use two columns; compact windows stack the panes. Take over the live canvas for touch input, then return control to the agent. Switching to a floating window additionally requires overlay permission.")}</p>
<p>{t("小米平板真机验证：在右侧收藏文章，切换全屏、返回伴随、切到悬浮再返回。收藏状态、应用进程与显示会话均保持；横竖屏旋转也沿用同一会话。全屏在黑色背景上按原比例居中，保留应用内容原色。此时系统栏收起，可从边缘滑出。","Verified on a Xiaomi tablet: save an article, go full screen, return, float the app and return again. The saved state, app process and display session persisted. Rotation also kept the session. Full screen centers the original portrait canvas against black. System bars hide and can be revealed with an edge swipe.")} <a href="{link('portrait')}">{t("竖屏实拍","Portrait capture")} ↗</a></p><div id="view-picks" hidden aria-label="{t('平板展示状态','Tablet views')}">{tabs}</div><div class="steps">{''.join(steps)}</div></section>
<section><h2>{t("切换与接管","Transitions and control")}</h2>
<p>{t("平板录屏展示同一个应用从伴随到全屏、转为悬浮再返回的过程。伴随与全屏之间沿同一块画布调整大小；拖动分隔条可以调整宽屏下的两侧比例。","This tablet recording follows the same app from side by side to full screen, into a floating window and back. Side-by-side and full-screen views resize one canvas. Drag the divider to adjust the wide layout.")}</p>
<video controls preload="none" playsinline poster="{link('companion')}" aria-label="{t('小米平板实机切换演示','Xiaomi tablet transition recording')}"><source src="assets/display-modes/transition.mp4" type="video/mp4"></video>
<div class="handoff-notes"><div><h3>{t("接管与交还","Take over and return")}</h3><p>{t("接管当前任务的应用后，同一任务对该应用的下一次界面操作会等待。交还时，旧点击会返回重新观察提示，助手读取当前页面后才能继续操作。小米 12 Pro 的受控聊天任务验证了可见等待提示、点按交还、旧点击拒绝和重新观察。","Taking control makes the task’s next UI operation on that app wait. On return, a queued click receives a fresh-observation response. The agent must inspect the current page before acting. The visible waiting notice, return action, stale click rejection and fresh observation were tested in a controlled Xiaomi 12 Pro chat.")} <a href="{link('handoff-notice')}">{t("接管通知实拍","Handoff notice capture")} ↗</a></p></div><div><h3>{t("窄屏与折叠姿态","Compact windows and folding postures")}</h3><p>{t("窗口较窄时，助手和应用上下排列。设备上报分隔折痕或遮挡铰链时，布局为两侧或上下区域留出铰链宽度。窄屏及平板旋转已真机验证；书本式、桌面式及窗口外折痕有几何回归，折叠机实测仍待补。","Compact windows stack the agent and app. A reported separating or occluding hinge divides the usable regions in book or tabletop posture. Compact layout and tablet rotation were device-tested. Hinge geometry has test coverage; physical foldable validation is pending.")} <a href="{link('compact')}">{t("手机伴随实拍","Phone companion capture")} ↗</a></p></div><div><h3>{t("拖动与缩放","Drag and resize")}</h3><p>{t("移动迷你窗后会吸附到屏幕侧边。轻点放大，再拖动下方角部调整大小；内容按应用画布比例缩放。普通悬浮状态保留系统栏安全区，全屏接管另行处理。系统 PiP 的位置和尺寸由 Android 管理。 伴随工具栏将应用名、全屏、悬浮和接管合到一行。模式图标为 20dp，点按目标至少 48dp。悬浮时可在助手中的小胶囊直接返回伴随或全屏。","Move a mini window to dock it at the edge. Tap to expand, then drag a lower corner to resize. Content keeps its canvas aspect ratio. Floating bounds respect system bars; full-screen takeover uses its own insets. Android manages system PiP placement and sizing. One toolbar row holds the app name, full screen, float and takeover. The 20dp mode icons have touch targets of at least 48dp. While floating, the compact controls in the chat can restore either the companion or the full-screen view.")}</p></div></div></section>
<section><h2>{t("独立显示的 Activity 接管","Activity takeover on an isolated display")}</h2><p>{t("可信显示服务和定向输入就绪时，Activity 接管无需悬浮窗授权。接管页获得焦点后才确认控制权转移。若选择悬浮窗或悬浮缩略图，仍需开启系统悬浮权限，可在显示设置页主动打开授权。","When a trusted display provider and display-scoped input are ready, Activity takeover works without overlay permission. Orbit confirms control after the takeover window gains focus. Floating windows and floating thumbnails still require overlay permission, which you can open from display setup.")}</p></section>
<section><h2>{t("手机展示模式与权限","Phone display modes & permissions")}</h2><p>{t("以下截图来自小米 12 Pro 上的独立阅读清单演示应用。权限列描述展示所需的条件；访问实体主屏、数据或设备传感器另按相应权限控制。","These screenshots show a dedicated reading-list demo on Xiaomi 12 Pro. The requirements describe presentation access. Physical-screen control, data and sensor access have separate permissions.")}</p><div class="cards">{''.join(cards)}</div></section>
<footer><a href="index{suf}">← Orbit</a> · {t("真机记录","Device captures")} · 2026-12-03</footer></main></body></html>'''


if __name__ == "__main__":
    for english in (False, True):
        (ROOT / ("display-modes.en.html" if english else "display-modes.html")).write_text(render(english))
