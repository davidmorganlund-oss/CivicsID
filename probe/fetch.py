import hashlib, json, pathlib, sys
sys.path.insert(0, "pipeline")
import build
out = pathlib.Path("probe/out"); out.mkdir(parents=True, exist_ok=True)
index = {}
for line in pathlib.Path("probe/urls.txt").read_text().splitlines():
    line = line.strip()
    if not line or line.startswith("#"):
        continue
    name, url = line.split(None, 1)
    try:
        r = build.get(url)
        body = r.content
        (out / name).write_bytes(body)
        index[name] = {"url": url, "status": r.status_code, "final": r.url, "type": r.headers.get("Content-Type", ""), "bytes": len(body)}
    except Exception as exc:
        index[name] = {"url": url, "error": f"{type(exc).__name__}: {exc}"[:300]}
(out / "index.json").write_text(json.dumps(index, indent=1))
