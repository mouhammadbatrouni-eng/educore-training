# Training Center home: one card per lesson folder. Reads each lesson's index.html for title, lede and chips.
import os, re, html, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORDER = [("hr", "HR"), ("evaluation", "HR"), ("payroll", "HR"), ("educore-team", "Staff App"), ("classes", "School Setup")]
tpl = open(os.path.join(ROOT, "classes/index.html")).read().split("\n")
head = "\n".join(tpl[:150])
head = re.sub(r"<title>.*?</title>", "<title>Educore Training Center</title>", head)
head = re.sub(r'<meta name="description" content=".*?">', '<meta name="description" content="Video lessons for every Educore module.">', head)
head = head.replace("</style>", """
.lessons{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(300px,100%),1fr));gap:18px}
.card{display:flex;flex-direction:column;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);overflow:hidden;text-decoration:none;color:inherit;box-shadow:var(--shadow);transition:transform .2s var(--ease,ease),border-color .2s}
.card:hover{transform:translateY(-3px);border-color:var(--blue)}
.card:focus-visible{outline:2px solid var(--blue);outline-offset:3px}
.card img{display:block;width:100%;aspect-ratio:16/9;object-fit:cover;background:#000}
.card .body{padding:16px 18px 18px;display:flex;flex-direction:column;gap:6px;flex:1}
.card .tag{font-size:12px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:var(--blue)}
.card h3{font-size:18px;font-weight:600}
.card p{margin:0;font-size:14px;color:var(--text)}
.card .meta{margin-top:auto;padding-top:8px;font-size:13px;color:var(--muted)}
main.hub .wrap{display:block;padding-block:32px 64px}
</style>""")
topbar = "\n".join(tpl[150:164])
script = "\n".join(tpl)[("\n".join(tpl)).index("<script>\n/* theme switch"):]
script = script[:script.index("/* chapters */")] + "</script>\n</body>\n</html>\n"

cards = []
for slug, tag in ORDER:
    p = os.path.join(ROOT, slug, "index.html")
    if not os.path.exists(p): continue
    s = open(p).read()
    h1 = re.sub(r"<[^>]+>", "", re.search(r"<h1>(.*?)</h1>", s).group(1))
    lede = re.search(r'<div class="hero">.*?<p>(.*?)</p>', s, re.S).group(1)
    chips = re.findall(r"<span>(Video · [\d:]+|\d+ steps)</span>", s)
    cards.append(f'''      <a class="card" href="{slug}/">
        <img src="{slug}/poster.jpg" alt="" loading="lazy">
        <div class="body"><span class="tag">{tag}</span><h3>{h1}</h3><p>{lede}</p><span class="meta">{" · ".join(chips)}</span></div>
      </a>''')

body = f'''{topbar}

<div class="hero">
  <div class="wrap">
    <span class="eyebrow"><i></i>Educore Training Center</span>
    <h1>Learn Educore, <span>one module at a time</span></h1>
    <p>Short narrated videos with step-by-step guides for school admins and staff.</p>
    <div class="chips"><span>{len(cards)} lessons</span><span>Light and dark mode</span></div>
  </div>
</div>

<main class="hub">
  <div class="wrap">
    <div class="lessons">
{chr(10).join(cards)}
    </div>
  </div>
</main>

<footer><div class="wrap"><span><b>Educore</b> Systems and Technologies</span><span>Training Center</span></div></footer>

'''
open(os.path.join(ROOT, "index.html"), "w").write(head + "\n" + body + script)
for f in ["logo.png", "logo-white.png", "favicon.ico"]: shutil.copy(os.path.join(ROOT, "classes", f), ROOT)
print(len(cards), "cards")
