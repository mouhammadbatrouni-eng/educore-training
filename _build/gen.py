# Build an Educore Training lesson page from a rendered HyperFrames-free ffmpeg episode.
# usage: python3 gen.py <slug> <episode work dir> <video.mp4> <poster time s> <eyebrow> <h1 lead> <h1 highlight> <audience>
import sys, os, re, json, glob, shutil, subprocess, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
slug, work, video, poster_t, eyebrow, h1a, h1b, audience = sys.argv[1:9]
tpl = open(os.path.join(ROOT, "classes/index.html")).read().split("\n")
g = {}; exec(open(os.path.join(work, "shots.py")).read(), g); S = g["S"]

# shot start times in the rendered video
starts, t = [], 0.0
for i in range(len(S)):
    starts.append(t); t += json.load(open(os.path.join(work, f"seg/{i:02d}.json")))["L"]
total = t
fmt = lambda s: f"{int(s)//60}:{int(s)%60:02d}"
esc = html.escape

# group shots into steps
steps = []
for i, (lab, txt, *_ ) in enumerate(S):
    m = re.match(r"Step (\d+) · (.+)", lab)
    if not m: continue
    if not steps or steps[-1]["n"] != int(m[1]):
        steps.append({"n": int(m[1]), "title": m[2], "t": starts[i], "lines": []})
        txt = re.sub(r"^Step \d+: [^.]+\.\s*", "", txt)
    steps[-1]["lines"].append(txt)
if not steps:   # overview episodes: each new label is a chapter
    for i, (lab, txt, *_ ) in enumerate(S):
        if lab == S[0][0]: continue
        if not steps or steps[-1]["title"] != lab:
            steps.append({"n": len(steps) + 1, "title": lab, "t": starts[i], "lines": []})
        steps[-1]["lines"].append(txt)
lede = S[1][1].replace("In this tutorial, you'll ", "").rstrip(".")
lede = lede[0].upper() + lede[1:] + "."

def step_html(s):
    first, rest = s["lines"][0], s["lines"][1:]
    ul = "<ul>" + "".join(f"<li>{esc(x)}</li>" for x in rest) + "</ul>" if rest else ""
    return (f'          <li class="step"><h3>{esc(s["title"])} <button class="jump" data-t="{s["t"]:.1f}">{fmt(s["t"])}</button></h3>\n'
            f'            <p>{esc(first)}</p>{ul}\n          </li>')

ch = [[0, "Introduction"]] + [[round(s["t"], 1), s["title"]] for s in steps] + [[round(starts[-1], 1), "Wrap-up"]]
title = f"{h1a} {h1b}".strip()

head = "\n".join(tpl[:150])
head = re.sub(r"<title>.*?</title>", f"<title>{esc(title)} · Educore Training</title>", head)
head = re.sub(r'<meta name="description" content=".*?">', f'<meta name="description" content="Educore training: {esc(lede)}">', head)
topbar = "\n".join(tpl[150:164]).replace('href="#"', 'href="../"')
main_tpl = "\n".join(tpl[174:])

hero = f'''<div class="hero">
  <div class="wrap">
    <span class="eyebrow"><i></i>{esc(eyebrow)}</span>
    <h1>{esc(h1a)} <span>{esc(h1b)}</span></h1>
    <p>{esc(lede)}</p>
    <div class="chips"><span>Video · {fmt(total)}</span><span>{len(steps)} step{"s" if len(steps)!=1 else ""}</span><span>{esc(audience)}</span></div>
  </div>
</div>
'''
main = f'''<main>
  <div class="wrap">
    <div class="lesson">
      <div class="player">
        <video id="vid" controls playsinline preload="metadata" poster="poster.jpg">
          <source src="{slug}.mp4" type="video/mp4">
        </video>
        <div class="nowbar"><span class="dot"></span><span>Now playing: <b id="now">Introduction</b></span></div>
      </div>

      <section>
        <h2>Step by step</h2>
        <ol class="steps">
{chr(10).join(step_html(s) for s in steps)}
        </ol>
      </section>
    </div>

    <aside aria-label="Video chapters">
      <header><h2>Chapters</h2><small id="clock">0:00 / {fmt(total)}</small></header>
      <div class="progress"><i id="bar"></i></div>
      <ol class="chapters" id="chapters"></ol>
    </aside>
  </div>
</main>

<footer><div class="wrap"><span><b>Educore</b> Systems and Technologies</span><span>Training Center · {esc(h1b)}</span></div></footer>
'''
script = main_tpl[main_tpl.index("<script>"):]
script = re.sub(r"const CH=\[.*?\];", "const CH=" + json.dumps(ch, ensure_ascii=False) + ";", script, flags=re.S)
script = script.replace("v.duration||226.5", f"v.duration||{total:.1f}")

out = os.path.join(ROOT, slug); os.makedirs(out, exist_ok=True)
open(os.path.join(out, "index.html"), "w").write(head + "\n" + topbar + "\n\n" + hero + "\n" + main + "\n" + script)
shutil.copy(video, os.path.join(out, f"{slug}.mp4"))
for f in ["logo.png", "logo-white.png", "favicon.ico"]: shutil.copy(os.path.join(ROOT, "classes", f), out)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", poster_t, "-i", video, "-frames:v", "1", "-vf", "scale=1280:-1", "-q:v", "4", os.path.join(out, "poster.jpg")], check=True)
print(slug, fmt(total), len(steps), "steps")
