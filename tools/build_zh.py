#!/usr/bin/env python3
"""生成胡旭麟中文主页。

数据来源与英文站完全一致（data/*.json），因此中英文不会各自漂移：
定时任务更新 JSON 后，两边一起重建。

    python3 tools/build_zh.py
"""
import hashlib
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")

# 语言互跳。中文站上线后把 EN_SITE 指向英文站域名，英文站把 ZH_SITE 指向中文站。
EN_SITE = "https://huxulin1993.github.io/"

MENU = [
    ("index.html", "首页"),
    ("publications.html", "论文"),
    ("patents.html", "专利"),
    ("honors.html", "荣誉"),
    ("projects.html", "项目"),
    ("contact.html", "联系"),
]


def css_ver():
    return hashlib.md5(open(os.path.join(ROOT, "styles.css"), "rb").read()).hexdigest()[:8]


def esc(s):
    """Escape for HTML, unescaping any stray entity first (see the English build)."""
    s = html.unescape(str(s or "")).replace("\xa0", " ")
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def head(active, title, desc):
    items = "".join(
        '<a href="%s"%s>%s</a>\n' % (h, ' class="on"' if h == active else "", t)
        for h, t in MENU)
    return ('<!DOCTYPE html>\n<html lang="zh-CN">\n<head>\n'
            '  <meta charset="UTF-8" />\n'
            '  <meta name="viewport" content="width=device-width, initial-scale=1.0" />\n'
            '  <title>%s</title>\n'
            '  <meta name="description" content="%s" />\n'
            '  <link rel="stylesheet" href="styles.css?v=%s" />\n'
            '</head>\n<body>\n\n'
            '<header class="topbar">\n  <div class="wrap topbar-in">\n'
            '    <div class="brand"><a href="index.html">\n'
            '      <div class="cn">胡旭麟</div>\n'
            '      <div class="en">Xulin Hu</div>\n'
            '    </a></div>\n'
            '    <nav class="menu">\n%s'
            '      <a class="lang" href="%s" title="English site">EN</a>\n'
            '    </nav>\n  </div>\n</header>\n\n<main class="wrap">\n'
            % (title, desc, css_ver(), items, EN_SITE))


FOOT = ('</main>\n\n<footer>\n  <div class="wrap">\n'
        '    <div>© 胡旭麟　成都大学临床医学院 / 附属医院</div>\n'
        '    <div class="en">English site: <a href="%s">huxulin1993.github.io</a></div>\n'
        '  </div>\n</footer>\n\n</body>\n</html>\n' % EN_SITE)


def load(name):
    p = os.path.join(DATA, name)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


# ------------------------------------------------------------------ 首页
def build_index():
    pubs = load("publications.json")
    pats = load("patents.json")["patents"]
    hon = load("honors.json")
    projs = load("projects.json")
    meta = load("paper_meta.json") or []
    rep = load("selected.json")["selected"]

    total = sum(len(v) for v in pubs["years"].values())
    highly = sum(1 for r in meta if (r.get("cited") or 0) >= 100)

    o = ['<section class="hero">\n  <div class="hero-grid">\n'
         '    <div class="portrait"><img src="assets/headshot.jpg" alt="胡旭麟" /></div>\n'
         '    <div>\n'
         '      <h1>胡旭麟</h1>\n'
         '      <p class="title">博士 · 副教授 · 硕士生导师　|　成都大学临床医学院、附属医院</p>\n'
         '      <p class="bio">本科毕业于四川大学化学专业，博士毕业于中国科学院大学高分子化学与物理专业，'
         '于四川大学生物治疗全国重点实验室从事博士后研究。主要研究方向为生物医学工程、生物3D打印、'
         '组织工程修复与聚合物合成加工，聚焦感染性骨缺损、软骨与椎间盘修复、宫腔粘连防治等组织创伤的微创修复。</p>\n'
         '      <div class="tags">\n'
         '        <span class="tag">生物3D / 4D 打印</span>\n'
         '        <span class="tag">形状记忆支架</span>\n'
         '        <span class="tag">水凝胶与微球体系</span>\n'
         '        <span class="tag">感染性骨缺损修复</span>\n'
         '      </div>\n'
         '      <div class="links">\n'
         '        <a class="btn solid" href="publications.html">论文成果</a>\n'
         '        <a class="btn" href="patents.html">专利</a>\n'
         '        <a class="btn" href="projects.html">科研项目</a>\n'
         '        <a class="btn" href="%s">English</a>\n'
         '      </div>\n    </div>\n  </div>\n' % EN_SITE]
    o.append('  <ul class="figures">\n'
             '    <li><div class="n">%d</div><div class="t">期刊论文</div></li>\n'
             '    <li><div class="n">%d</div><div class="t">发明专利</div></li>\n'
             '    <li><div class="n">%d</div><div class="t">高被引论文</div></li>\n'
             '    <li><div class="n">%d</div><div class="t">主持项目</div></li>\n'
             '  </ul>\n</section>\n' % (total, len(pats), highly, len(projs)))

    # ---- 成果时间线 ----
    items = []
    for r in rep:                                  # 代表作
        y = str(r.get("year") or "")
        if y.isdigit():
            items.append((int(y), "论文", r.get("title") or "",
                          "%s %s" % (r.get("journal") or "", r.get("year") or ""), "代表作"))
    for p in pats:
        y = (p.get("filing_date") or "")[:4]
        if y.isdigit():
            items.append((int(y), "专利", p.get("title_zh") or "", p.get("number") or "",
                          "已授权" if "Granted" in (p.get("status") or "") else "申请公开"))
    for a in hon.get("awards", []):
        y = str(a.get("year") or "")
        if not y.isdigit():
            y = "2000"          # 年份未标注的排在最后，而不是被丢弃
        items.append((int(y), "获奖", a.get("title_zh") or "",
                      a.get("role") or "", "本人" if a.get("category") == "own" else ""))
    for pr in projs:
        y = str(pr.get("year") or "")
        if y.isdigit():
            items.append((int(y), "项目", pr.get("title_zh") or "", pr.get("funder_zh") or "",
                          pr.get("grant_no") or ""))

    items.sort(key=lambda x: (-x[0], x[1]))
    kind_cls = {"论文": "", "专利": "patent", "获奖": "award", "项目": "project"}
    o.append('<section>\n  <div class="sec-head">\n    <h2>成果时间线</h2>\n'
             '    <p>按年份倒序汇总：代表作、全部专利、全部获奖与主持项目。'
             '完整论文列表见<a href="publications.html">论文</a>页。</p>\n'
             '  </div>\n  <ul class="timeline">\n')
    for y, kind, title, sub, note in items:
        o.append('    <li class="tl-item %s">\n'
                 '      <div class="tl-year">%d</div>\n'
                 '      <div class="tl-card">\n'
                 '        <h3><span class="tl-kind %s">%s</span>%s</h3>\n'
                 '        <p class="tl-meta">%s%s</p>\n'
                 '      </div>\n    </li>\n'
                 % (kind_cls[kind], y, kind_cls[kind], kind, esc(title),
                    esc(sub), ("　·　" + esc(note)) if note else ""))
    o.append('  </ul>\n</section>\n')
    return head("index.html", "胡旭麟 | 成都大学 · 副教授",
                "胡旭麟，成都大学临床医学院、附属医院副教授，研究方向为生物3D打印、形状记忆支架与组织工程修复。") + "".join(o) + FOOT


# --------------------------------------------------------------- 论文
def build_publications():
    d = load("publications.json")
    rep = load("selected.json")["selected"]
    years = d["years"]
    total = sum(len(v) for v in years.values())
    o = ['<section>\n  <div class="sec-head">\n    <h2>论文成果</h2>\n'
         '    <p>共 %d 篇英文期刊论文。论文以英文原题列出（学术惯例），按年份倒序。</p>\n'
         '  </div>\n' % total]

    o.append('  <div class="card">\n    <h3>代表作</h3>\n'
             '    <p class="muted">按期刊影响因子选取，作者身份为一作、共同一作或通讯作者。</p>\n'
             '    <ul class="paperlist rep">\n')
    for r in rep:
        note = ('　<span class="muted">（%s）</span>' % esc(r["note"])) if r.get("note") else ""
        o.append('      <li>%s%s</li>\n' % (esc(r.get("text") or ""), note))
    o.append('    </ul>\n  </div>\n')

    for y in sorted(years, key=lambda x: -int(x)):
        o.append('  <div class="yeargroup">\n    <h3>%s 年（%d 篇）</h3>\n'
                 '    <ul class="paperlist">\n' % (y, len(years[y])))
        for e in years[y]:
            o.append('      <li>%s</li>\n' % esc(e))
        o.append('    </ul>\n  </div>\n')
    o.append('</section>\n')
    return head("publications.html", "论文成果 | 胡旭麟",
                "胡旭麟的英文期刊论文列表，按年份倒序。") + "".join(o) + FOOT


# --------------------------------------------------------------- 专利
def build_patents():
    d = load("patents.json")
    ps = sorted(d["patents"], key=lambda x: x["filing_date"], reverse=True)
    o = ['<section>\n  <div class="sec-head">\n    <h2>发明专利</h2>\n'
         '    <p>共 %d 项，其中已授权 %d 项。数据来源：Google Patents 发明人检索。</p>\n'
         '  </div>\n  <div class="grid2">\n'
         % (len(ps), sum(1 for x in ps if "Granted" in (x.get("status") or "")))]
    for x in ps:
        granted = "Granted" in (x.get("status") or "")
        o.append('    <div class="card">\n'
                 '      <span class="badge%s">%s</span>\n'
                 '      <h4>%s</h4>\n'
                 '      <p class="muted">%s</p>\n'
                 '      <p class="muted">发明人：%s</p>\n'
                 '      <p class="muted">申请日 %s　·　公开日 %s%s</p>\n'
                 '    </div>\n'
                 % (" own" if granted else "", "已授权" if granted else "申请公开",
                    esc(x.get("title_zh") or x.get("title_en")), esc(x.get("assignee") or ""),
                    esc("、".join(x.get("inventors") or [])), x["filing_date"], x["publication_date"],
                    ("　·　授权日 " + x["grant_date"]) if x.get("grant_date") else ""))
    o.append('  </div>\n</section>\n')
    return head("patents.html", "发明专利 | 胡旭麟",
                "胡旭麟的发明专利清单。") + "".join(o) + FOOT


# --------------------------------------------------------------- 荣誉
def build_honors():
    d = load("honors.json")
    o = ['<section>\n']
    own = [a for a in d.get("awards", []) if a.get("category") == "own"]
    stu = [a for a in d.get("awards", []) if a.get("category") != "own"]

    def cards(rows, badge_cls=""):
        out = []
        for a in rows:
            out.append('    <div class="card">\n')
            if a.get("year"):
                out.append('      <span class="badge%s">%s</span>\n' % (badge_cls, esc(a["year"])))
            if a.get("role"):
                out.append('      <span class="badge">%s</span>\n' % esc(a["role"]))
            out.append('      <h4>%s</h4>\n' % esc(a.get("title_zh") or a.get("title_en")))
            if a.get("work"):
                out.append('      <p>%s</p>\n' % esc(a["work"]))
            if a.get("members"):
                out.append('      <p class="muted">团队成员：%s</p>\n' % esc("、".join(a["members"])))
            if a.get("note"):
                out.append('      <p class="muted">%s</p>\n' % esc(a["note"]))
            out.append('    </div>\n')
        return out

    if own:
        o.append('  <div class="sec-head"><h2>本人获奖</h2></div>\n  <div class="grid2">\n')
        o += cards(own, " own")
        o.append('  </div>\n')
    if stu:
        o.append('  <div class="sec-head"><h2>指导学生获奖</h2>\n'
                 '    <p>由本人担任指导教师的竞赛与项目。</p></div>\n  <div class="grid2">\n')
        o += cards(stu)
        o.append('  </div>\n')

    o.append('  <div class="sec-head"><h2>学术任职</h2>\n'
             '    <p>期刊编委与学会兼职。</p></div>\n  <div class="grid2">\n'
             '    <div class="card">\n      <h3>期刊编委 / 学术编辑</h3>\n      <ul>\n')
    for e in d["editorial"]:
        o.append('        <li>%s　%s</li>\n' % (esc(e["journal"]), esc(e.get("role") or "")))
    o.append('      </ul>\n    </div>\n    <div class="card">\n'
             '      <h3>学会与顾问任职</h3>\n      <ul>\n')
    for s in d["service"]:
        o.append('        <li>%s　%s</li>\n' % (esc(s.get("org") or ""), esc(s.get("role") or "")))
    o.append('      </ul>\n    </div>\n  </div>\n')

    if d.get("media"):
        o.append('  <div class="sec-head"><h2>媒体报道</h2></div>\n  <div class="grid2">\n')
        for m in sorted(d["media"], key=lambda x: -int(x.get("year") or 0)):
            o.append('    <div class="card">\n      <span class="badge">%s</span>\n'
                     '      <span class="badge">%s</span>\n      <h4><a href="%s">%s</a></h4>\n'
                     '    </div>\n'
                     % (esc(m.get("year") or ""), esc(m.get("outlet") or ""),
                        esc(m.get("url") or "#"), esc(m.get("title_zh") or "")))
        o.append('  </div>\n')

    o.append('  <div class="sec-head"><h2>学生培养</h2></div>\n  <div class="card">\n'
             '    <p>%s</p>\n  </div>\n' % esc(d["training"]["zh"]))
    o.append('</section>\n')
    return head("honors.html", "荣誉与任职 | 胡旭麟",
                "胡旭麟的获奖、学术任职与媒体报道。") + "".join(o) + FOOT


# --------------------------------------------------------------- 项目
def build_projects():
    d = load("projects.json")
    o = ['<section>\n  <div class="sec-head">\n    <h2>科研项目</h2>\n'
         '    <p>本人主持的纵向科研项目，共 %d 项。</p>\n  </div>\n  <div class="grid2">\n' % len(d)]
    unverified = 0
    for pr in sorted(d, key=lambda x: -int(x.get("year") or 0)):
        mark = ""
        if pr.get("title_zh_status") == "translated-unverified":
            unverified += 1
            mark = ' <span class="muted">（项目名待核对）</span>'
        o.append('    <div class="card">\n'
                 '      <span class="badge">%s</span>\n      <span class="badge">主持</span>\n'
                 '      <h4>%s%s</h4>\n'
                 '      <p class="muted">%s</p>\n'
                 '      <p class="muted">项目编号：%s</p>\n    </div>\n'
                 % (esc(pr.get("year") or ""), esc(pr.get("title_zh") or ""), mark,
                    esc(pr.get("funder_zh") or ""), esc(pr.get("grant_no") or "")))
    o.append('  </div>\n')
    if unverified:
        o.append('  <p class="tip">说明：%d 个项目的官方中文名称未能从公开渠道核实，'
                 '现用名为英文名称的回译，标注「待核对」。如有出入请告知更正。</p>\n' % unverified)
    o.append('</section>\n')
    return head("projects.html", "科研项目 | 胡旭麟",
                "胡旭麟主持的科研项目。") + "".join(o) + FOOT


# --------------------------------------------------------------- 联系
def build_contact():
    o = ['<section>\n  <div class="sec-head"><h2>联系方式</h2></div>\n  <div class="grid2">\n'
         '    <div class="card">\n      <h3>单位</h3>\n'
         '      <p>成都大学临床医学院、附属医院</p>\n'
         '      <p class="muted">四川省成都市</p>\n'
         '      <h3 style="margin-top:18px;">邮箱</h3>\n'
         '      <p><a href="mailto:huxulin1993@163.com">huxulin1993@163.com</a></p>\n'
         '    </div>\n    <div class="card">\n      <h3>学术标识</h3>\n'
         '      <p>ORCID：<a href="https://orcid.org/0000-0002-6610-1344">0000-0002-6610-1344</a></p>\n'
         '      <p class="muted">欢迎在生物材料、生物制造与再生医学方向开展合作。</p>\n'
         '    </div>\n  </div>\n</section>\n']
    return head("contact.html", "联系方式 | 胡旭麟",
                "胡旭麟的联系方式。") + "".join(o) + FOOT


if __name__ == "__main__":
    pages = {"index.html": build_index, "publications.html": build_publications,
             "patents.html": build_patents, "honors.html": build_honors,
             "projects.html": build_projects, "contact.html": build_contact}
    for name, fn in pages.items():
        open(os.path.join(ROOT, name), "w", encoding="utf-8").write(fn())
    print("已生成:", ", ".join(pages))
    print("styles.css 版本:", css_ver())
