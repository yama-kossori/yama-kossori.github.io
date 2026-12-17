"""再生回数（data/views.json）の表示。yama・CLAN QUEEN・寺田てら の 3 サイトで同じファイルを使う。

数字は ~/knowledge-os/raw/ado_x/fan_sites.py が毎朝書き出す {"date": "YYYY-MM-DD", "yt": {動画ID: 回数}}。
"""
import html, json, os

esc = html.escape
_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "views.json")
VIEWS = json.load(open(_p, encoding="utf-8")) if os.path.exists(_p) else {"date": "", "yt": {}}
OKU = 100_000_000
STEPS = [n * 10_000 for n in (10, 50, 100, 200, 300, 500, 1000, 2000, 3000, 5000)] + [OKU * k for k in range(1, 100)]

CSS = """
.vc{display:block;font-size:12px;font-weight:400;color:var(--sub);font-variant-numeric:tabular-nums;line-height:1.6}
.vr{list-style:none;margin:12px 0 0;padding:0}.vr li{display:grid;grid-template-columns:2em 112px minmax(0,1fr) auto;gap:12px;align-items:center;padding:8px 0;border-bottom:1px solid var(--line)}
.vr .no{font-weight:800;color:var(--sub);text-align:right}.vr img{width:112px;aspect-ratio:16/9;object-fit:cover;border-radius:6px}
.vr b{display:block;line-height:1.45}.vr .tag{display:inline-block;font-size:11px;color:var(--sub);border:1px solid var(--line);border-radius:99px;padding:0 7px}
.vr .num{font-size:15px;font-weight:700;text-decoration:none;color:var(--ink);white-space:nowrap;font-variant-numeric:tabular-nums}.vr .num:hover{text-decoration:underline}
.nx{margin:0;padding-left:1.2em}
.vf{display:flex;gap:6px;flex-wrap:wrap}.vf button{font:inherit;font-size:13.5px;padding:5px 14px;border-radius:99px;border:1px solid var(--line);background:var(--card);color:var(--ink);cursor:pointer}
.vf button.on{background:var(--ac2);border-color:var(--ac2);color:#fff}
@media(max-width:600px){.vr li{grid-template-columns:1.6em 80px minmax(0,1fr);gap:8px}.vr img{width:80px}.vr .num{grid-column:3}}
"""


def man(n):
    """1億9979万回 / 165万回 / 9.5万回 の形（1 万未満はそのまま）"""
    if n < 10_000:
        return f"{n:,}回"
    if n < 1_000_000:
        return f"{n // 1000 / 10:g}万回"
    o, m = divmod(n // 10_000, 10_000)
    return (f"{o}億" if o else "") + (f"{m}万" if m or not o else "") + "回"


def views(m):
    return VIEWS["yt"].get(m.get("id"), 0)


def vline(m):
    return f'<span class="vc">▶ {man(views(m))}再生</span>' if views(m) else ""


def paren(a):
    """添え書き。曲名に同じ言葉が入っていれば付けない"""
    return "" if a[2] in a[1] else f"（{esc(a[2])}）"


def body(items, groups, lead, note, question, date_label):
    """items: [(曲名, 添え書き, グループ, mv.json の項目)]、groups: [(グループ, ボタンの名前)]（1 種類以下なら絞り込みを出さない）"""
    seen, vs = set(), []
    for nm, sub, g, m in items:
        if views(m) and m["id"] not in seen:
            seen.add(m["id"])
            vs.append((nm, sub, g, m["id"], views(m)))
    vs.sort(key=lambda x: -x[4])
    stats = [(t, sum(x[4] >= t for x in vs)) for t in (OKU, 10_000_000, 1_000_000, 100_000)]
    stats = [x for x in stats if x[1]][:2]
    sh = "".join(f"<div><b>{n}</b>本が {man(t)}超え</div>" for t, n in stats)
    near = sorted(((v / t, nm, sub, t, t - v) for nm, sub, _, _, v in vs for t in [next(s for s in STEPS if s > v)] if v >= t * 0.8), key=lambda x: -x[0])
    nh = "".join(f"<li><b>{esc(a[1])}</b>{paren(a)} — {man(a[3])}まで あと {man(a[4])}</li>" for a in near[:8])
    rows = "".join(
        f'<li data-g="{g}"><span class="no">{i}</span><img src="https://i.ytimg.com/vi/{vid}/mqdefault.jpg" alt="" loading="lazy">'
        f'<span><b>{esc(nm)}</b><span class="tag">{esc(sub)}</span></span>'
        f'<a class="num" href="https://www.youtube.com/watch?v={vid}" target="_blank" rel="noopener">{man(v)}</a></li>'
        for i, (nm, sub, g, vid, v) in enumerate(vs, 1))
    have = {x[2] for x in vs}
    gs = [g for g in groups if g[0] in have]
    flt = js = ""
    if len(gs) > 1:
        flt = '<div class="vf"><button class="on" data-f="all">すべて</button>' + "".join(f'<button data-f="{g}">{esc(n)}</button>' for g, n in gs) + "</div>"
        js = ("<script>(function(){var B=[].slice.call(document.querySelectorAll('.vf button')),L=[].slice.call(document.querySelectorAll('.vr li'));"
              "B.forEach(function(b){b.onclick=function(){var i=0;B.forEach(function(x){x.classList.toggle('on',x===b)});"
              "L.forEach(function(e){var ok=b.dataset.f==='all'||e.dataset.g===b.dataset.f;e.style.display=ok?'':'none';if(ok)e.firstChild.textContent=++i})}})})()</script>")
    return (f'<section><h1>再生回数の記録</h1><p class="lead">{lead.format(n=len(vs))}</p><div class="stats">{sh}</div>'
            f'<p class="notice" style="margin-top:12px">{date_label} 時点。YouTube に表示されている数字を、毎朝記録しています。{note}</p></section>'
            + (f'<section><h2 class="sec-t">🎉 もうすぐの節目</h2><ul class="nx">{nh}</ul></section>' if nh else "")
            + f'<section>{flt}<ol class="vr">{rows}</ol><p>{question}</p></section>{js}'), len(vs)
