"""One self-contained page per research run."""
from html import escape as e

from scout.learn import MOST, START
from scout.signals import MAKE, SKILL, SKIP, WATCH

CSS = """
:root{color-scheme:light dark;--bg:light-dark(#fff,#16181d);--ink:light-dark(#16181d,#f2f1ec);--soft:light-dark(#5a5d68,#b4b6c0);--line:light-dark(#d8dae0,#3a3d47);--blue:light-dark(#1c43c9,#93abff);--track:light-dark(#e6e8ee,#2d3039)}
*{box-sizing:border-box;min-width:0}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.5 system-ui,sans-serif}
header,section{padding:clamp(24px,4vw,52px) max(5vw,16px)}header{background:#1c43c9;color:#fff}.in{max-width:1120px;margin:auto}
.demo{background:#ffd84d;color:#16181d;padding:10px max(5vw,16px);font-weight:600}
h1{font-size:clamp(34px,5.5vw,60px);line-height:1.02;letter-spacing:-.03em;margin:6px 0 14px}h2{font-size:28px;line-height:1.15;margin:0 0 18px}h3{font-size:21px;line-height:1.2;margin:0 0 6px}
p{margin:0 0 10px;max-width:68ch}.lead{font-size:20px}.two{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:clamp(24px,5vw,64px)}
svg{display:block;width:100%;height:150px}.bar{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr) 78px;gap:12px;align-items:center;margin:7px 0}
.bar i{display:block;height:12px;background:var(--track);border-radius:3px;overflow:hidden}.bar i b{display:block;height:100%;background:var(--blue)}
blockquote{margin:0;padding:10px 0;border-bottom:1px solid var(--line)}ul,ol{padding-left:20px;margin:0 0 12px}small,.soft{font-size:15px;color:var(--soft)}
.row{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,.8fr) minmax(0,2fr) 60px;gap:6px 20px;padding:13px 0;border-top:1px solid var(--line)}.row p{margin:0}.row b:last-child{text-align:right}
@media(max-width:700px){.two{grid-template-columns:minmax(0,1fr)}.row{grid-template-columns:minmax(0,1fr) 50px}.row p,.row span{grid-column:1/-1}.row b:last-child{grid-column:2;grid-row:1}}
"""


def chart(weeks):
    top = max(weeks) or 1
    pts = " ".join(f"{i / (len(weeks) - 1) * 600:.1f},{146 - w / top * 136:.1f}" for i, w in enumerate(weeks))
    return (f'<svg viewBox="0 0 600 150" preserveAspectRatio="none" role="img" aria-label="Weekly searches over {len(weeks)} weeks">'
            f'<polyline points="{pts}" fill="none" stroke="#ffd84d" stroke-width="4" vector-effect="non-scaling-stroke"/></svg>')


def signed(n):
    return f"{'up' if n >= 0 else 'down'} {abs(n)}%"


def items(values):
    return "<ul>" + "".join(f"<li>{e(v)}</li>" for v in values) + "</ul>"


def render(run, demo=False):
    rows = run["items"]
    picks = [r for r in rows if r["decision"] in (MAKE, SKILL)]
    best = picks[0] if picks else None
    question = "What should we make?" if run["kind"] == "products" else "Which theme should come next?"
    notes = (["Sample data. Every product, number and review is invented."] if run["sample"] else []) + (
        ["The AI replies in this demo were prepared in advance."] if demo else [])
    banner = f'<div class="demo">{" ".join(notes)}</div>' if notes else ""
    if run["failed"]:
        banner += f'<div class="demo">Scout didn’t finish because {e(run["stopped"])}. Treat this as incomplete.</div>'
    if best:
        t = best["trend"]
        head = (f'<div class="in two"><div><p class="lead">{question}</p><h1>{e(best["name"])}</h1><p class="lead">{e(best["look"]["angle"])}.</p>'
                f'<p>{e(best["decision"])}. {e(best["reason"])}</p></div><div>{chart(best["weekly_searches"])}'
                f'<p>Searches are {e(t["name"])}: {signed(t["vs_recent"])} on the previous three months and {signed(t["vs_last_year"])} on last year.</p></div></div>')
        bars = "".join(f'<div class="bar"><span>{k}</span><i><b style="width:{v / MOST[k] * 100:.0f}%"></b></i><span>{v} of {MOST[k]}</span></div>'
                       for k, v in best["points"].items())
        quotes = "".join(f'<blockquote>“{e(c["quote"])}”</blockquote>' for c in best["look"]["complaints"])
        known = run["lessons"]
        guess = (f'<h3 style="margin-top:24px">What Scout expects</h3><p>About {best["expected_sales"]} sales in 8 weeks. {e(known["confidence"])}, '
                 f'with {known["results"]} past predictions to learn from.</p>' + (items(known["learned"]) if known["learned"] else ""))
        doubt = f'<h3 style="margin-top:24px">Why it could fail</h3><p>{e(best["doubt"]["doubt"])}</p>' if best["doubt"] else ""
        body = (f'<section><div class="in two"><div><h2>{best["score"]} points out of 100</h2>{bars}{guess}{doubt}</div>'
                f'<div><h2>What buyers complain about</h2>{quotes}</div></div></section>')
        if run["brief"]:
            b = run["brief"]
            body += (f'<section style="background:var(--track)"><div class="in"><h2>Draft brief for Creator</h2><p class="lead">{e(b["working_title"])}: {e(b["promise"])}</p>'
                     f'<p>For: {e(b["audience"])}</p><div class="two"><div><h3>Must have</h3>{items(b["must_have"])}</div><div><h3>Avoid</h3>{items(b["avoid"])}</div></div>'
                     f'<p><strong>{e(b["status"])}.</strong></p></div></section>')
    else:
        head = f'<div class="in"><p class="lead">{question}</p><h1>Nothing yet</h1><p class="lead">No candidate had strong enough evidence.</p></div>'
        body = ""
    table = "".join(f'<div class="row"><b>{e(r["name"])}</b><span>{e(r["decision"])}</span><p>{e(r["reason"])}</p><b>{r["score"]}</b></div>' for r in rows)
    steps = "".join(f'<li>Opened {e(", ".join(r["opened"]))}. <span class="soft">{e(r["why"])}.</span></li>' for r in run["rounds"])
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Scout research report</title><style>{CSS}</style></head><body>{banner}
<header>{head}</header>{body}
<section><div class="in"><h2>Everything it considered</h2>{table}<p class="soft">The number is points out of 100. Candidates Scout didn’t open can’t earn the last 20.</p></div></section>
<section><div class="in"><h2>How it got here</h2><ol><li>Scanned {len(rows)} candidates by the numbers.</li>{steps}</ol>
<p>Quotes rejected because they weren’t in the reviews: {run["rejected_quotes"]}. Stopped because {e(run["stopped"])}.</p>
<p class="soft">Data up to {e(run["data_until"])}. {run["calls"]} AI calls, about ${run["cost"]:.2f}. Recent reviews stand in for sales, so this shows likely demand, not guaranteed sales.</p></div></section>
</body></html>"""


def render_loop(rounds, without):
    top = max([r["predicted"] for r in rounds] + [r["sold"] for r in rounds] + [1])
    total, plain = sum(r["sold"] for r in rounds), sum(r["sold"] for r in without)
    bar = lambda label, n, colour: (f'<div class="bar"><span>{label}</span><i><b style="width:{n / top * 100:.0f}%;background:{colour}"></b></i><span>{n}</span></div>')
    rows = "".join(
        f'<div class="turn"><div><small>Round {r["round"]}</small><h3>{e(r["name"])}</h3><small>{e(r["confidence"])}</small>'
        + (f'<p style="margin-top:8px"><strong>Changed its mind.</strong> Before learning, it would have picked {e(r["instead_of"])}.</p>' if r["instead_of"] else "") + '</div>'
        f'<div>{bar("Expected", r["predicted"], "#8a8f9e")}{bar("Sold", r["sold"], "var(--blue)")}</div>'
        f'<div>{items(r["learned"]) if r["learned"] else "<p>No change yet.</p>"}</div></div>' for r in rounds)
    last = rounds[-1]["worth"]
    high = max(*last.values(), *START.values())
    weights = "".join(f'<div class="bar"><span>{k}</span><i><b style="width:{last[k] / high * 100:.0f}%"></b></i><span>{START[k]:.0f} → {last[k]:.0f}</span></div>' for k in MOST)
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Scout learning loop</title><style>{CSS}
.turn{{display:grid;grid-template-columns:minmax(0,.8fr) minmax(0,1.2fr) minmax(0,1.5fr);gap:8px 32px;padding:18px 0;border-top:1px solid var(--line)}}
@media(max-width:700px){{.turn{{grid-template-columns:minmax(0,1fr)}}}}</style></head><body>
<div class="demo">Simulation. Every theme, sale and review is invented, and the AI replies were prepared in advance.</div>
<header><div class="in"><p class="lead">{len(rounds)} rounds of picking, selling and learning</p><h1>Scout predicts, checks and changes its mind</h1>
<p class="lead">Before each product, Scout says how many it expects to sell. When the sales arrive, it adjusts how much each good sign counts.</p></div></header>
<section><div class="in"><h2>What happened</h2>{rows}</div></section>
<section style="background:var(--track)"><div class="in two"><div><h2>How many sales each good sign adds</h2>{weights}<p class="soft">Scout’s first guess, then what it learned after the last round. These are the most each sign can add in eight weeks.</p></div>
<div><h2>Did learning help?</h2><p class="lead">In this run, Scout sold {total} with learning and {plain} without.</p><p>These invented buyers were designed to disagree with Scout’s first guess. I also picked this market because the change of mind is easy to see. Across 300 random ones, learning made predictions about 25% closer but raised sales by only about 2%.</p></div></div></section>
</body></html>"""
