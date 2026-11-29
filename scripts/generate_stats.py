"""Generates assets/stats.svg from live GitHub data (run by the workflow)."""
import json, os, urllib.request
from html import escape

LOGIN = os.environ.get("GH_USER", "150202-Pratham")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
ACCENT = ["#00E5FF", "#7C4DFF"]
FALLBACK = {"Java": "#E76F00", "C": "#6B7280", "JavaScript": "#F7DF1E", "TypeScript": "#3178C6",
            "Python": "#3776AB", "HTML": "#E34F26", "CSS": "#8B5CF6", "Shell": "#4EAA25"}

QUERY = """query($login:String!,$after:String){user(login:$login){
 followers{totalCount} pullRequests{totalCount}
 contributionsCollection{totalCommitContributions}
 repositories(first:100,after:$after,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false){
  totalCount pageInfo{hasNextPage endCursor}
  nodes{stargazerCount forkCount languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}}}}}"""

def gql(after):
    req = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN, "after": after}}).encode(),
        headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        return json.load(r)["data"]["user"]

def fetch():
    after, nodes, first = None, [], None
    while True:
        u = gql(after); first = first or u
        repos = u["repositories"]; nodes += repos["nodes"]
        if not repos["pageInfo"]["hasNextPage"]: break
        after = repos["pageInfo"]["endCursor"]
    langs = {}
    for n in nodes:
        for e in n["languages"]["edges"]:
            name = e["node"]["name"]
            c = langs.setdefault(name, [0, e["node"]["color"] or FALLBACK.get(name, "#9CA3AF")])
            c[0] += e["size"]
    return {"repos": first["repositories"]["totalCount"],
            "commits": first["contributionsCollection"]["totalCommitContributions"],
            "prs": first["pullRequests"]["totalCount"],
            "stars": sum(n["stargazerCount"] for n in nodes),
            "forks": sum(n["forkCount"] for n in nodes),
            "followers": first["followers"]["totalCount"], "langs": langs}

def bar(pct, color):
    n = 20; filled = max(1, round(pct / 100 * n)) if pct > 0 else 0
    on = ("10" * n)[:filled]
    return (f'<tspan fill="{color}">{on}</tspan><tspan fill="#2A3140">{"0" * (n - filled)}</tspan>')

def render(d):
    W, H = 800, 330
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="GitHub stats and language breakdown">',
         '<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="#00E5FF"/><stop offset="1" stop-color="#7C4DFF"/></linearGradient></defs>',
         "<style>text{font-family:'JetBrains Mono','Fira Code',Consolas,Menlo,monospace}.v{font-size:19px;font-weight:700;fill:#F3F4F6}"
         ".k{font-size:11px;fill:#6B7280}.h{font-size:11px;fill:#6B7280;letter-spacing:1px}.n{font-size:12px;font-weight:700;fill:#E5E7EB}"
         ".p{font-size:12px;fill:#9CA3AF}.b{font-size:12px;letter-spacing:1px}</style>",
         f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="#0B0F19" stroke="#1F2937"/>',
         f'<rect x="1" y="1" width="{W-2}" height="3" rx="1.5" fill="url(#g)"/>']
    stats = [("Repos", d["repos"], ACCENT[0]), ("Commits (1y)", d["commits"], ACCENT[1]), ("PRs", d["prs"], ACCENT[0]),
             ("Stars", d["stars"], ACCENT[1]), ("Forks", d["forks"], ACCENT[0]), ("Followers", d["followers"], ACCENT[1])]
    for i, (k, v, c) in enumerate(stats):
        x = 40 + i * 125
        o.append(f'<rect x="{x}" y="34" width="14" height="3" rx="1.5" fill="{c}"/>')
        o.append(f'<text class="v" x="{x}" y="66">{v:,}</text><text class="k" x="{x}" y="84">{escape(k)}</text>')
    o.append('<text class="h" x="40" y="128">LANGUAGES BREAKDOWN</text>')
    total = sum(v[0] for v in d["langs"].values()) or 1
    top = sorted(d["langs"].items(), key=lambda kv: -kv[1][0])[:10]
    for idx, (name, (size, color)) in enumerate(top):
        col, row = divmod(idx, 5)
        x, y = 40 + col * 380, 160 + row * 32
        pct = size / total * 100
        o.append(f'<circle cx="{x+4}" cy="{y-4}" r="4" fill="{color}"/>'
                 f'<text class="n" x="{x+16}" y="{y}">{escape(name)}</text>'
                 f'<text class="p" x="{x+110}" y="{y}">{pct:.1f}%</text>'
                 f'<text class="b" x="{x+170}" y="{y}" xml:space="preserve">{bar(pct, color)}</text>')
    o.append("</svg>")
    return "\n".join(o)

if __name__ == "__main__":
    os.makedirs("assets", exist_ok=True)
    open("assets/stats.svg", "w", encoding="utf-8").write(render(fetch()))
    print("wrote assets/stats.svg")
