def site_header(lang, page='index'):
    def t(zh, en):
        return zh if lang == 'zh' else en

    home = '' if page == 'index' else ('index.html' if lang == 'zh' else 'index.en.html')
    links = (
        ('virtual-media', '画面与声音', 'Camera & audio'),
        ('screens', '桌面', 'Desktop'),
        ('demos', '阿洛', 'Alo'),
        ('capabilities', '功能', 'Features'),
        ('compatibility', '兼容性', 'Compatibility'),
        ('tablet', '平板', 'Tablet'),
    )
    menu = ''.join(f'<a href="{home}#{anchor}">{t(zh,en)}</a>' for anchor, zh, en in links)
    languages = ''.join(
        f'<a href="{page}{".en" if key == "en" else ""}.html?lang={key}" data-language="{key}" lang="{key}"'
        + (' aria-current="true"' if key == lang else '') + f'>{label}</a>'
        for key, label in [('zh', '中文'), ('en', 'EN')]
    )
    return (
        f'<header><a class="brand" href="{home or "#"}"><span class="logo"></span>orbit'
        f'<span class="brand-tag">{t("星轨","")}</span></a>'
        f'<nav aria-label="{t("主导航","Main navigation")}">{menu}'
        f'<div class="language-switch" aria-label="Language">{languages}</div>'
        f'<a class="nav-contact" href="{home}#feedback">{t("问题反馈","Feedback")}</a></nav></header>'
    )
