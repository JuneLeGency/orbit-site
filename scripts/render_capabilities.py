"""Render both static versions of the public capability matrix."""
from html import escape
from pathlib import Path

from capability_catalog import CHANNELS, CONNECT, CONNECT_ROWS, RUNTIME, RUNTIME_ROWS, ROW_LEVEL, LEVELS

ROOT = Path(__file__).resolve().parents[1]
STATUS = {"Y": ("支持", "Available", "●"), "P": ("部分支持", "Partial", "◐"),
          "N": ("无直接入口", "No direct route", "—"), "U": ("未单列", "Unspecified", "·")}


def render(lang):
    i = int(lang == "en")
    suffix = ".en.html" if i else ".html"
    def t(zh, en):
        return (zh, en)[i]

    def table(anchor, title, subtitle, columns, rows):
        header = "".join(f'<th scope="col" data-col="{key}">{CHANNELS[key][i]}</th>' for key in columns)
        body = []
        levels = ROW_LEVEL["Apps & host" if anchor == "runtime" else "System & session connectors"]
        assert len(levels) == len(rows)
        for (zh, en, coverage, commands, zh_note, en_note), level in zip(rows, levels):
            assert len(coverage) == len(columns) and set(coverage) <= STATUS.keys()
            cells = []
            for key, state in zip(columns, coverage):
                label = STATUS[state][i]
                cells.append(f'<td data-col="{key}" data-state="{state}"><span class="mark {state}" title="{label}" aria-hidden="true">{STATUS[state][2]}</span><span class="sr-only">{label}</span></td>')
            body.append(f'<tr><th scope="row"><details><summary>{escape(t(zh,en))}</summary><small class="proof">{LEVELS[level][i]}</small><code>{escape(commands)}</code><p>{escape(t(zh_note,en_note))}</p></details></th>{"".join(cells)}</tr>')
        return f'''<section class="matrix" id="{anchor}"><h2>{title}</h2><p>{subtitle}</p><div class="scroll" role="region" tabindex="0" aria-label="{title}"><table><thead><tr><th scope="col">{t("能力","Capability")}</th>{header}</tr></thead><tbody>{"".join(body)}</tbody></table></div></section>'''

    name=t("能力与调用通道","Capabilities & access routes")
    options="".join(f'<option value="{k}">{v[i]}</option>' for k,v in CHANNELS.items())
    legend="".join(f'<span><b class="mark {s}">{v[2]}</b>{v[i]}</span>' for s,v in STATUS.items())
    intro=t("按命令或通道查找能力。展开名称可查看调用方式、所需权限和验证范围。",
            "Explore what the agent can do and how to call it. Expand a capability for interfaces, permissions and verification scope.")
    tables=table("runtime",t("应用与宿主","Apps & host"),t("管理分身时指定虚拟空间和准确包名。请先启用 Runtime、对应通道和变更权限。内置 Shell 通过 startrek-orbit-app --json 调用。","Select a virtual space and the exact package. Enable Runtime, the chosen route and mutation access for app changes. The agent shell uses startrek-orbit-app --json."),RUNTIME,RUNTIME_ROWS)
    tables+=table("connectors",t("系统与会话连接器","System & session connectors"),t("内置函数通过结构化参数调用。部分系统能力由 Agent 经 shell_execute 运行原生命令。Desktop MCP 单独配对授权。","Built-in functions take structured arguments. The agent also runs native commands via shell_execute. Desktop MCP has separate pairing and authorization."),CONNECT,CONNECT_ROWS)
    return f'''<!doctype html><html lang="{t("zh-CN","en")}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{name} · Orbit</title><meta name="description" content="{intro}"><link rel="icon" href="assets/favicon.svg"><link rel="alternate" hreflang="zh-CN" href="capabilities.html?lang=zh"><link rel="alternate" hreflang="en" href="capabilities.en.html?lang=en"><script src="assets/locale.js?v=20261202"></script><link rel="stylesheet" href="assets/capability-matrix.css"><script defer src="assets/capability-matrix.js"></script></head><body>
<header><div class="wrap mast"><a class="brand" href="index{suffix}"><img src="assets/favicon.svg" alt="">Orbit</a><nav aria-label="{t("语言","Language")}"><a href="capabilities.html?lang=zh" data-language="zh" lang="zh" {"aria-current=true" if not i else ""}>中文</a><a href="capabilities.en.html?lang=en" data-language="en" lang="en" {"aria-current=true" if i else ""}>EN</a></nav></div></header>
<main class="wrap"><div class="intro"><a class="back" href="index{suffix}#capabilities">← {t("返回功能总览","Feature overview")}</a><h1>{name}</h1><p>{intro}</p><div class="jump"><a href="display-modes{suffix}">{t("展示模式与权限","Display modes & permissions")} ↗</a><a href="#runtime">{t("应用与宿主","Apps & host")} <b>{len(RUNTIME_ROWS)}</b></a><a href="#connectors">{t("系统与会话连接器","System & session connectors")} <b>{len(CONNECT_ROWS)}</b></a></div></div>
<div class="tools" hidden><label>{t("搜索能力或命令","Search by capability or command")}<input type="search" id="q" placeholder="{t("例如：短信、VoIP、agent-find","e.g. SMS, VoIP, agent-find")}"></label><label>{t("调用通道","Access route")}<select id="channel"><option value="">{t("全部通道","All routes")}</option>{options}</select></label><button id="reset">{t("重置","Reset")}</button></div>
<div class="legend">{legend}</div><p id="count" aria-live="polite" data-unit="{t(" 项能力"," capabilities")}" data-one="{t(" 项能力"," capability")}"></p><p id="empty" hidden>{t("没有匹配项。请调整搜索词或通道。","No matches. Change your search or route.")}</p>
{tables}
<aside><h2>{t("如何阅读这张表","Reading the matrix")}</h2><p>{t("支持状态描述接口覆盖面。部分支持包括经其他工具调用、仅提供查询或只支持部分动作。未单列表示现有统计没有独立结论。验证标签对应展开说明中的实例，各通道的验收范围可能不同。","Coverage describes the interface. Partial includes indirect access, read-only access or a subset of actions. Unspecified means the inventory has no separate finding. Each evidence label applies to the example in the expanded note; verification varies by route.")}</p><p>{t("MCP stdio 桥接设备 MCP HTTP。签名 AIDL 面向获准的 Android 调用方。Android AppFunctions 两套目录各有 26 个接口，均有 API 36 真机调用记录。","MCP stdio bridges to the device HTTP service. Signed AIDL serves authorized Android clients. Both Android AppFunctions catalogs contain 26 interfaces, each with a recorded call on API 36 hardware.")}</p><p>{t("设备 MCP 的实际工具清单随功能、授权和开关变化，可用 tools/list 查询。宿主内部调用可由 connectHost 绑定当前 Orbit 的 Binder 服务，连接状态和草稿操作另有宿主专用接口。","The device MCP tool list varies with features, permissions and switches. Query it with tools/list. Inside Orbit, connectHost binds the host’s Binder service; connection status and draft operations also have host-specific interfaces.")}</p></aside>
<footer>Orbit · <time datetime="2026-12-16">2026-12-16</time></footer></main></body></html>'''


if __name__ == "__main__":
    for language, file in (("zh", "capabilities.html"), ("en", "capabilities.en.html")):
        (ROOT / file).write_text(render(language), encoding="utf-8")
