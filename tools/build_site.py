"""Builds lesson notes (Markdown + static HTML site) from episode script.json files."""
import json, html
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "site"
EPISODES = [
    {"n": 1, "slug": "ep1-airport-to-hotel", "title": "Tokyo Day 1: Airport to Hotel", "jp": "空港からホテルへ",
     "src": "/home/claude/tokyo-pilot/script/script.json", "video": "https://www.youtube.com/watch?v=Qy9nGIXRfOo",
     "blurb": "Mia lands at Narita and makes it all the way to her hotel in Shinjuku.", "published": True},
    {"n": 2, "slug": "ep2-konbini", "title": "Konbini: Breakfast Like a Local", "jp": "コンビニ",
     "src": "/home/claude/kotoba-ep2/script/script.json", "video": "https://youtube.com/@KotobaTrip",
     "blurb": "Mia's first convenience store run: what staff will ask you, and how to answer.", "published": False},
]
e = html.escape

def collect(d):
    lessons, extras = [], []
    for s in d["scenes"]:
        if s["type"] == "dialogue":
            l = {"phrase": s["phrase"], "chunks": s["chunks"], "note": "", "cards": [], "by": s.get("phraseBy", "traveler")}
            for line in s["lines"]:
                if line.get("role") == "note":
                    l["note"] = line["text"]
                elif line.get("card") and line.get("role") in ("prompt", "reply", "reply2"):
                    who = "You" if line["voice"] == "traveler" else "Staff"
                    l["cards"].append((who, line["card"]))
            lessons.append(l)
        elif s["type"] == "map":
            extras.append(("🗺 Route", [x["text"] for x in s["lines"]], []))
        elif s["type"] == "tip":
            extras.append(("🚃 Train manners", [x["text"] for x in s["lines"] if x["voice"] == "narrator"], [{"jp": "マナーモード", "romaji": "manā mōdo", "en": "silent mode"}]))
        elif s["type"] == "pattern":
            cards = []
            for x in s["lines"]:
                if x.get("role") == "example": cards.append(x["card"])
            extras.append(("🔑 Two question shortcuts", ["___ wa doko desu ka? = Where is ___?", "___ wa nan desu ka? = What is ___?"], cards))
        elif s["type"] == "labels":
            extras.append(("🏷 Read the shelf", [], [{"jp": "おにぎり", "romaji": "onigiri", "en": "rice ball"}, {"jp": "お茶", "romaji": "ocha", "en": "green tea"}, {"jp": "サンドイッチ", "romaji": "sandoitchi", "en": "sandwich"}, {"jp": "弁当", "romaji": "bentō", "en": "boxed meal"}]))
        elif s["type"] == "lifesaver":
            extras.append(("🛟 Lifesaver replies", ["Use these anywhere when someone talks too fast."], [x["card"] for x in s["lines"] if x.get("role") == "ls"]))
        elif s["type"] == "trash":
            extras.append(("🗑 Trash tip", [x["text"] for x in s["lines"][1:]], [{"jp": "燃えるゴミ", "romaji": "moeru gomi", "en": "burnable trash"}, {"jp": "ペットボトル", "romaji": "petto botoru", "en": "plastic bottles"}, {"jp": "缶・びん", "romaji": "kan / bin", "en": "cans / glass"}]))
    return lessons, extras

def to_md(ep, lessons, extras):
    o = [f"# Mia's Japan Ep.{ep['n']}: {ep['title']}", "", f"> {ep['blurb']}", "", f"▶ Watch the episode: {ep['video']}", "", "## Phrases at a glance", "", "| # | Japanese | Romaji | Meaning |", "|---|---|---|---|"]
    for i, l in enumerate(lessons, 1):
        p = l["phrase"]; o.append(f"| {i} | {p['jp']} | {p['romaji']} | {p['en']} |")
    for i, l in enumerate(lessons, 1):
        p = l["phrase"]
        o += ["", f"## {i}. {p['jp']}", "", f"**{p['romaji']}** — *{p['en']}*" + ("  _(you'll hear this)_" if l["by"] == "staff" else ""), "", "| Part | Romaji | Meaning |", "|---|---|---|"]
        o += [f"| {c['jp']} | {c['romaji']} | {c['en']} |" for c in l["chunks"]]
        for who, c in l["cards"]:
            o.append(f"\n- **{who}:** {c['jp']} — {c['romaji']} — *{c['en']}*")
        if l["note"]: o += ["", f"> 💡 {l['note']}"]
    for title, texts, cards in extras:
        o += ["", f"## {title}", ""] + [f"- {t}" for t in texts]
        if cards:
            o += ["", "| Japanese | Romaji | Meaning |", "|---|---|---|"] + [f"| {c['jp']} | {c['romaji']} | {c['en']} |" for c in cards]
    o += ["", "---", "Made with ❤️ by Kotoba Trip · New episode every week"]
    return "\n".join(o)

CSS = """
:root{--ink:#1f2a44;--red:#e6402f;--teal:#2a7d7d;--bg:#fbf7ef;--card:#fffdf8}
*{box-sizing:border-box}body{margin:0;font-family:Nunito,system-ui,sans-serif;background:var(--bg);color:var(--ink);line-height:1.5}
.wrap{max-width:860px;margin:0 auto;padding:24px 18px 60px}
header{display:flex;align-items:center;gap:12px;margin-bottom:18px}header a{color:inherit;text-decoration:none;font-weight:900;font-size:22px}
.brand-jp{font-family:'Noto Sans JP',sans-serif;color:var(--red)}
h1{font-size:32px;line-height:1.15;margin:8px 0}h2{margin-top:36px;font-size:24px}
.tag{display:inline-block;background:var(--ink);color:#fff;font-weight:900;border-radius:8px;padding:3px 10px;font-size:13px;letter-spacing:1px}
.jp{font-family:'Noto Sans JP',sans-serif;font-weight:700}
.card{background:var(--card);border:3px solid var(--ink);border-radius:18px;padding:16px 18px;margin:14px 0}
.big{font-size:30px;color:var(--red)}.rom{color:var(--teal);font-weight:800}.en{color:#555;font-style:italic}
table{width:100%;border-collapse:collapse;margin:8px 0}td,th{text-align:left;padding:7px 8px;border-bottom:1px solid #e6dfd0}th{font-size:13px;color:#777}
.note{background:#fff7d6;border-left:6px solid #f2b134;padding:10px 14px;border-radius:10px;margin-top:10px}
.btn{display:inline-block;background:var(--red);color:#fff;text-decoration:none;font-weight:900;border-radius:12px;padding:10px 18px;margin:8px 0}
.hear{font-size:12px;background:var(--teal);color:#fff;border-radius:6px;padding:2px 8px;margin-left:8px;vertical-align:middle}
.ep{display:block;text-decoration:none;color:inherit}.ep:hover .card{border-color:var(--red)}
footer{margin-top:40px;color:#888;font-size:14px;text-align:center}
@media print{.btn,header a.home{display:none}}
"""
HEAD = '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{t}</title><link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@700&family=Nunito:wght@600;800;900&display=swap" rel="stylesheet"><link rel="stylesheet" href="{css}"></head><body><div class="wrap"><header><a href="{home}">🧳 <span class="brand-jp">言葉</span> Kotoba Trip</a></header>'
FOOT = '<footer>Kotoba Trip · Learn Japanese one scene at a time · New episode every week</footer></div></body></html>'

def tbl(cards):
    return "<table><tr><th>Japanese</th><th>Romaji</th><th>Meaning</th></tr>" + "".join(f"<tr><td class='jp'>{e(c['jp'])}</td><td class='rom'>{e(c['romaji'])}</td><td>{e(c['en'])}</td></tr>" for c in cards) + "</table>"

def to_html(ep, lessons, extras):
    o = [HEAD.format(t=e(f"Mia's Japan Ep.{ep['n']}: {ep['title']} – Lesson notes"), css="../style.css", home="../"),
         f"<span class='tag'>MIA'S JAPAN · EP.{ep['n']}</span><h1>{e(ep['title'])} <span class='jp' style='color:#2a9d8f'>{e(ep['jp'])}</span></h1><p>{e(ep['blurb'])}</p>",
         f"<a class='btn' href='{e(ep['video'])}'>▶ Watch the episode</a>",
         "<h2>Phrases at a glance</h2>", tbl([l["phrase"] for l in lessons])]
    for i, l in enumerate(lessons, 1):
        p = l["phrase"]
        o.append(f"<div class='card'><div class='jp big'>{i}. {e(p['jp'])}" + ("<span class='hear'>YOU'LL HEAR</span>" if l["by"] == "staff" else "") + f"</div><div class='rom'>{e(p['romaji'])}</div><div class='en'>“{e(p['en'])}”</div>")
        o.append("<table><tr><th>Part</th><th>Romaji</th><th>Meaning</th></tr>" + "".join(f"<tr><td class='jp'>{e(c['jp'])}</td><td class='rom'>{e(c['romaji'])}</td><td>{e(c['en'])}</td></tr>" for c in l["chunks"]) + "</table>")
        for who, c in l["cards"]:
            o.append(f"<p><b>{who}:</b> <span class='jp'>{e(c['jp'])}</span> · <span class='rom'>{e(c['romaji'])}</span> · <span class='en'>{e(c['en'])}</span></p>")
        if l["note"]: o.append(f"<div class='note'>💡 {e(l['note'])}</div>")
        o.append("</div>")
    for title, texts, cards in extras:
        o.append(f"<h2>{e(title)}</h2>" + "".join(f"<p>{e(t)}</p>" for t in texts) + (tbl(cards) if cards else ""))
    o.append(FOOT)
    return "".join(o)

OUT.mkdir(exist_ok=True); (ROOT / "notes").mkdir(exist_ok=True)
(OUT / "style.css").write_text(CSS)
items = []
for ep in [x for x in EPISODES if x.get("published")]:
    d = json.loads(Path(ep["src"]).read_text())
    lessons, extras = collect(d)
    (ROOT / "notes" / f"{ep['slug']}.md").write_text(to_md(ep, lessons, extras))
    (OUT / ep["slug"]).mkdir(exist_ok=True)
    (OUT / ep["slug"] / "index.html").write_text(to_html(ep, lessons, extras))
    items.append(f"<a class='ep' href='{ep['slug']}/'><div class='card'><span class='tag'>EP.{ep['n']}</span><h2 style='margin:8px 0 4px'>{e(ep['title'])} <span class='jp' style='color:#2a9d8f'>{e(ep['jp'])}</span></h2><p style='margin:0'>{e(ep['blurb'])}</p><p class='jp' style='margin:6px 0 0;color:#e6402f'>{' · '.join(e(l['phrase']['jp']) for l in lessons[:3])} …</p></div></a>")
(OUT / "index.html").write_text(HEAD.format(t="Kotoba Trip – Free Japanese lesson notes", css="style.css", home="./") +
    "<h1>Free lesson notes 📒</h1><p>Every episode of <b>Mia's Japan</b> comes with notes: every phrase, word-by-word breakdowns, how to answer, and culture tips. Print them, save them, take them to Japan.</p>" +
    "".join(reversed(items)) + FOOT)
(OUT / ".nojekyll").write_text("")
print("built", [p.name for p in OUT.iterdir()])
