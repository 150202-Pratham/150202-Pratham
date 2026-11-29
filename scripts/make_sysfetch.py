"""Generates assets/sysfetch.svg (terminal-style profile card).
Edit the ROWS list, then run:  python scripts/make_sysfetch.py
"""
from html import escape

USER = "pratham@github"
W_CH = 62          # characters per line (dot leaders pad to this)
LINE_H = 22
FONT = "'JetBrains Mono','Fira Code',Consolas,Menlo,'DejaVu Sans Mono',monospace"

ROWS = [
    ("title", "Pratham Garg"),
    ("rule",),
    ("kv", "Uptime", "Coding since 2024"),
    ("kv", "Version", "Software Engineering Student"),
    ("kv", "Kernel", "Backend Engineer"),
    ("kv", "Focus", "Java, Spring Boot, System Design"),
    ("kv", "Communities", "Kaksha Dev, Open Source Chandigarh, LeetCode"),
    ("blank",),
    ("kv", "Languages.Programming", "Java, C, JavaScript, Python"),
    ("kv", "Stack.Backend", "Spring Boot, Node.js, Express"),
    ("kv", "Stack.Frontend", "React, Tailwind, HTML/CSS"),
    ("kv", "Stack.Database", "MongoDB, MySQL"),
    ("kv", "Stack.Tools", "Linux, Git, Docker, Postman"),
    ("kv", "FunFact", "I read man pages for fun"),
    ("blank",),
    ("section", "- Contact"),
    ("kv", "LinkedIn", "/in/pratham-garg-11a945231"),
    ("kv", "Email", "prathamgarg1502@gmail.com"),
    ("kv", "LeetCode", "/pratham1502"),
    ("kv", "Discord", "discord.gg/prathamgarg_1612"),
]

KEY, DOTS, VAL, TITLE, PROMPT = "#00E5FF", "#3B4252", "#C9D1D9", "#A78BFA", "#7C4DFF"

def build():
    width = 640
    top = 70
    n_lines = len(ROWS) + 1
    height = top + n_lines * LINE_H + 40
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Pratham Garg terminal profile card">',
           '<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="#00E5FF"/><stop offset="1" stop-color="#7C4DFF"/></linearGradient></defs>',
           f'<style>text{{font-family:{FONT};font-size:14px;fill:{VAL}}}'
           '.l{animation:f .25s both}.c{animation:b 1s steps(1) infinite}'
           '@keyframes f{from{opacity:0}to{opacity:1}}@keyframes b{50%{opacity:0}}</style>',
           f'<rect x="1" y="1" width="{width-2}" height="{height-2}" rx="12" fill="#0B0F19" stroke="#1F2937"/>',
           f'<rect x="1" y="1" width="{width-2}" height="3" rx="1.5" fill="url(#g)"/>',
           '<path d="M1 13a12 12 0 0 1 12-12h614a12 12 0 0 1 12 12v22H1z" fill="#111827"/>',
           '<circle cx="24" cy="20" r="6" fill="#FF5F56"/><circle cx="44" cy="20" r="6" fill="#FFBD2E"/><circle cx="64" cy="20" r="6" fill="#27C93F"/>',
           f'<text x="{width//2}" y="25" text-anchor="middle" style="fill:#6B7280;font-size:13px">bash — {USER}</text>']
    y, i = top, 0
    def line(inner):
        nonlocal y, i
        out.append(f'<text class="l" style="animation-delay:{i*0.11:.2f}s" x="28" y="{y}" xml:space="preserve">{inner}</text>')
        y += LINE_H; i += 1
    line(f'<tspan style="fill:{KEY};font-weight:700">{USER}</tspan><tspan>:~$ ./sysfetch</tspan>')
    for r in ROWS:
        if r[0] == "title":
            line(f'<tspan style="fill:{TITLE};font-weight:700">{escape(r[1])}</tspan>')
        elif r[0] == "rule":
            line(f'<tspan style="fill:{DOTS}">{"-" * 32}</tspan>')
        elif r[0] == "section":
            line(f'<tspan style="fill:#6B7280;font-weight:700">{escape(r[1])} {"-" * 20}</tspan>')
        elif r[0] == "blank":
            y += LINE_H; i += 1
        else:
            k, v = r[1], r[2]
            dots = "." * max(3, W_CH - len(k) - len(v) - 2)
            line(f'<tspan style="fill:{KEY};font-weight:700">{escape(k)}</tspan>'
                 f'<tspan style="fill:{DOTS}"> {dots} </tspan><tspan>{escape(v)}</tspan>')
    out.append(f'<rect class="c" x="28" y="{y-12}" width="8" height="15" fill="{KEY}"/>')
    out.append('</svg>')
    return "\n".join(out)

if __name__ == "__main__":
    open("assets/sysfetch.svg", "w", encoding="utf-8").write(build())
    print("wrote assets/sysfetch.svg")
