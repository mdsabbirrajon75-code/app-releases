import json, os, urllib.request, urllib.error
OWNER = "mdsabbirrajon75-code"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
def get(url):
    headers = {"Accept":"application/vnd.github+json","User-Agent":"app-release-catalogue"}
    if TOKEN: headers["Authorization"] = "Bearer " + TOKEN
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as res: return json.load(res)
repos=[]
for page in range(1,6):
    batch=get(f"https://api.github.com/users/{OWNER}/repos?type=owner&sort=updated&per_page=100&page={page}")
    if not batch: break
    repos.extend(batch)
apps=[]
for repo in repos:
    if repo.get("fork") or repo.get("archived") or repo["name"] == OWNER: continue
    try:
        releases=get(f"https://api.github.com/repos/{OWNER}/{repo['name']}/releases?per_page=100")
    except urllib.error.HTTPError as e:
        print("Skipping",repo["name"],e); continue
    if not releases: continue
    releases.sort(key=lambda r:r.get("published_at") or "", reverse=True)
    clean=[]
    for rel in releases:
        clean.append({"tag_name":rel.get("tag_name"),"name":rel.get("name"),"body":rel.get("body"),"published_at":rel.get("published_at"),"html_url":rel.get("html_url"),"assets":[{"name":a.get("name"),"browser_download_url":a.get("browser_download_url")} for a in rel.get("assets",[])]})
    apps.append({"name":repo["name"],"description":repo.get("description") or "No description provided.","language":repo.get("language"),"html_url":repo.get("html_url"),"releases":clean,"latest":clean[0]})
apps.sort(key=lambda a:a["latest"].get("published_at") or "", reverse=True)
with open("apps.json","w",encoding="utf-8") as f: json.dump({"generated_at":__import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),"apps":apps},f,ensure_ascii=False,indent=2)
print(f"Generated catalogue with {len(apps)} app(s).")
