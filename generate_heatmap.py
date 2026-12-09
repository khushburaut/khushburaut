"""Builds contrib-heatmap.svg from your real GitHub contributions (last ~53 weeks)."""
import os, json, urllib.request, datetime

USER = os.environ.get("GH_USER", "khushburaut")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
Q = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
weeks{contributionDays{contributionCount date weekday}}}}}}"""

def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": Q, "variables": {"u": USER}}).encode(),
        headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(req))
    return d["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]

def color(n):
    if n == 0: return "#161b22"
    if n < 2:  return "#4a1d33"
    if n < 4:  return "#8a2f5a"
    if n < 7:  return "#d6457f"
    return "#F78FB3"

def build(weeks):
    S, G, X0, Y0 = 11, 3, 50, 44
    w = X0 + len(weeks) * (S + G) + 20
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 170" width="{w}" height="170">',
           '<style>text{font-family:Consolas,monospace;font-size:10px;fill:#8b949e}.t{font-size:13px;font-weight:700;fill:#F78FB3}</style>',
           '<text x="10" y="20" class="t">contributions --last-year</text>']
    last_m = None
    for i, wk in enumerate(weeks):
        d0 = datetime.date.fromisoformat(wk["contributionDays"][0]["date"])
        if d0.month != last_m:
            out.append(f'<text x="{X0 + i*(S+G)}" y="38">{d0.strftime("%b")}</text>'); last_m = d0.month
        for day in wk["contributionDays"]:
            y = Y0 + day["weekday"] * (S + G)
            out.append(f'<rect x="{X0 + i*(S+G)}" y="{y}" width="{S}" height="{S}" rx="2" fill="{color(day["contributionCount"])}">'
                       f'<title>{day["date"]}: {day["contributionCount"]}</title></rect>')
    for r, n in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        out.append(f'<text x="14" y="{Y0 + r*(S+G) + 9}">{n}</text>')
    out.append("</svg>")
    return "\n".join(out)

if __name__ == "__main__":
    open("contrib-heatmap.svg", "w").write(build(fetch()))
