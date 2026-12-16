# Put two lessons on one page, one below the other, each with its own player, steps and chapters.
# usage: python3 combine.py <target slug> <first lesson slug> <second lesson slug> <part 1 title> <part 2 title>
import sys, os, re, shutil, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
target, a, b, t1, t2 = sys.argv[1:6]
def page(slug):
    p = os.path.join(ROOT, slug, "index.html"); s = open(p).read()
    if 'class="part"' in s:            # already combined: use the saved single-lesson page
        s = open(os.path.join(ROOT, slug, "_single.html")).read()
    elif slug == target:
        open(os.path.join(ROOT, slug, "_single.html"), "w").write(s)
    return s
A, B = page(a), page(b)
main = lambda s: re.search(r"<main>\n(.*?)</main>", s, re.S).group(1)
ch = lambda s: re.search(r"const CH=(\[.*?\]);", s).group(1)
dur = lambda s: re.search(r'<span>Video · ([\d:]+)</span>', s).group(1)
d = os.path.join(ROOT, target); os.makedirs(d, exist_ok=True)
for f in ("logo.png", "logo-white.png", "favicon.ico"): shutil.copy(os.path.join(ROOT, "classes", f), d)
for slug, n in ((a, 1), (b, 2)):
    src = os.path.join(ROOT, slug)
    shutil.copy(os.path.join(src, f"{slug}.mp4"), os.path.join(d, f"part{n}.mp4"))
    shutil.copy(os.path.join(src, "poster.jpg"), os.path.join(d, f"poster{n}.jpg"))

def part(m, n, title, length):
    m = m.replace('id="vid"', f'id="vid{n}"').replace('id="now"', f'id="now{n}"').replace('id="chapters"', f'id="chapters{n}"')
    m = m.replace('id="bar"', f'id="bar{n}"').replace('id="clock"', f'id="clock{n}"')
    m = re.sub(r'poster="poster\.jpg"', f'poster="poster{n}.jpg"', m)
    m = re.sub(r'<source src="[^"]+"', f'<source src="part{n}.mp4"', m)
    m = m.replace('<header><h2>Chapters</h2>', f'<header><h2>Chapters · Part {n}</h2>')
    return (f'<main class="part" id="part{n}" data-n="{n}">\n  <div class="wrap parthead"><span class="pill">Part {n} · {length}</span><h2>{html.escape(title)}</h2></div>\n{m}</main>\n')

pre = A[:A.index("<main>")]
post = A[A.index("</main>") + len("</main>\n"):]
pre = pre.replace("</style>", """.parthead{display:flex!important;flex-direction:column;gap:6px;padding-block:36px 0!important;grid-template-columns:none!important}
.parthead h2{font-size:clamp(22px,3vw,30px);font-weight:700}
.parthead .pill{align-self:flex-start;font-size:12px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:#fff;background:var(--grad);border-radius:999px;padding:4px 12px}
main.part + main.part{border-top:1px solid var(--line)}
</style>""")
pre = re.sub(r'<div class="chips">.*?</div>', f'<div class="chips"><span>2 videos</span><span>Part 1 · {dur(A)}</span><span>Part 2 · {dur(B)}</span><span>For teachers and admins</span></div>', pre, flags=re.S)
body = part(main(A), 1, t1, dur(A)) + "\n" + part(main(B), 2, t2, dur(B))
script = f'''<script>
/* theme switch: follows the device until the viewer picks one, then remembers it */
(function(){{
  const root=document.documentElement,btn=document.getElementById("themeBtn"),lab=document.getElementById("themeLabel");
  const mq=matchMedia("(prefers-color-scheme: dark)");
  const current=()=>root.getAttribute("data-theme")||(mq.matches?"dark":"light");
  function sync(){{const d=current()==="dark";lab.textContent=d?"Light mode":"Dark mode";btn.setAttribute("aria-label",d?"Switch to light mode":"Switch to dark mode")}}
  btn.addEventListener("click",()=>{{const next=current()==="dark"?"light":"dark";root.setAttribute("data-theme",next);try{{localStorage.setItem("educore-theme",next)}}catch(e){{}}sync()}});
  mq.addEventListener&&mq.addEventListener("change",sync);sync();
}})();

/* chapters, one set per video */
const fmt=s=>{{s=Math.floor(s);return Math.floor(s/60)+":"+String(s%60).padStart(2,"0")}};
const vids=[];
function wire(n,CH){{
  const v=document.getElementById("vid"+n),list=document.getElementById("chapters"+n),scope=document.getElementById("part"+n);vids.push(v);
  CH.forEach(([t,name])=>{{const li=document.createElement("li");li.innerHTML=`<button type="button"><span class="t">${{fmt(t)}}</span><span>${{name}}</span></button>`;li.querySelector("button").onclick=()=>go(t);list.appendChild(li)}});
  function go(t){{v.currentTime=t;const p=v.play();if(p&&p.catch)p.catch(()=>{{}});v.scrollIntoView({{behavior:matchMedia("(prefers-reduced-motion: reduce)").matches?"auto":"smooth",block:"center"}})}}
  scope.querySelectorAll(".jump").forEach(b=>b.onclick=()=>go(+b.dataset.t));
  let last=-1;
  function tick(){{const t=v.currentTime,d=v.duration||CH[CH.length-1][0];let k=0;CH.forEach(([s],i)=>{{if(t>=s-0.05)k=i}});
    if(k!==last){{[...list.children].forEach((li,i)=>li.classList.toggle("on",i===k));document.getElementById("now"+n).textContent=CH[k][1];last=k}}
    document.getElementById("bar"+n).style.width=(t/d*100)+"%";document.getElementById("clock"+n).textContent=fmt(t)+" / "+fmt(d)}}
  v.addEventListener("timeupdate",tick);v.addEventListener("seeked",tick);v.addEventListener("loadedmetadata",tick);tick();
  v.addEventListener("play",()=>vids.forEach(o=>{{if(o!==v)o.pause()}}));
}}
wire(1,{ch(A)});
wire(2,{ch(B)});
</script>
</body>
</html>
'''
post = post[:post.index("<script>")]
out = pre + body + "\n" + post + script
open(os.path.join(d, "index.html"), "w").write(out)
print("ok", target)
