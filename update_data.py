# -*- coding: utf-8 -*-
"""동행복권 공식 사이트에서 로또 6/45 역대 당첨 번호를 받아 data/draws.json 에 저장하고
로또추첨기.html 을 다시 만든다. 이미 받은 회차는 건너뛰므로 매주 한 번 실행하면 된다.
사용: python update_data.py          (새 회차만 받기 + HTML 만들기)
      python update_data.py --build  (받지 않고 HTML만 다시 만들기)
"""
import json, os, sys, time, urllib.request, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data", "draws.json")
URL = "https://www.dhlottery.co.kr/lt645/selectPstLt645Info.do?srchLtEpsd={}"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}


class FetchError(Exception):
    pass


def fetch(no, tries=4):
    for attempt in range(tries):
        try:
            req = urllib.request.Request(URL.format(no), headers=UA)
            with urllib.request.urlopen(req, timeout=20) as r:
                j = json.loads(r.read().decode("utf-8"))
            lst = (j.get("data") or {}).get("list") or []
            if not lst:
                return None
            d = lst[0]
            if int(d["ltEpsd"]) != no:
                return None
            nums = sorted(int(d[f"tm{i}WnNo"]) for i in range(1, 7))
            ymd = str(d["ltRflYmd"])
            return {
                "no": no,
                "date": f"{ymd[:4]}-{ymd[4:6]}-{ymd[6:]}",
                "n": nums,
                "b": int(d["bnsWnNo"]),
                "w1": int(d.get("rnk1WnNope") or 0),       # 1등 당첨자 수
                "a1": int(d.get("rnk1WnAmt") or 0),        # 1등 1인당 금액
                "w2": int(d.get("rnk2WnNope") or 0),
                "a2": int(d.get("rnk2WnAmt") or 0),
                "w3": int(d.get("rnk3WnNope") or 0),
                "a3": int(d.get("rnk3WnAmt") or 0),
                "sales": int(d.get("rlvtEpsdSumNtslAmt") or 0),  # 해당 회차 판매액
            }
        except Exception as e:  # 네트워크 오류는 잠시 쉬고 다시
            print(f"  {no}회 다시 시도 ({e})")
            time.sleep(2 + attempt * 2)
    raise FetchError(f"{no}회를 받지 못했습니다. 동행복권 사이트가 응답하지 않습니다(점검 중이거나 인터넷 문제). 잠시 뒤 다시 실행하세요.")


def validate(d):
    assert len(d["n"]) == 6 and len(set(d["n"])) == 6, d
    assert all(1 <= x <= 45 for x in d["n"]) and 1 <= d["b"] <= 45 and d["b"] not in d["n"], d


def load():
    if os.path.exists(DATA):
        with open(DATA, encoding="utf-8") as f:
            return {d["no"]: d for d in json.load(f)["draws"]}
    return {}


def save(draws):
    out = sorted(draws.values(), key=lambda d: d["no"])
    nos = [d["no"] for d in out]
    assert nos == list(range(1, len(nos) + 1)), "빠진 회차가 있습니다"
    for d in out:
        validate(d)
    with open(DATA, "w", encoding="utf-8") as f:
        json.dump({"source": "동행복권 dhlottery.co.kr 당첨결과",
                   "updated": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
                   "draws": out}, f, ensure_ascii=False, separators=(",", ":"))
    return out


def kst_now():
    return datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=9)


def drawn_yet(draws, no):
    """그 회차 추첨(토 20:35)과 결과 게시가 끝났을 시각(21:30)이 지났는지. 자료가 없으면 일단 시도."""
    if not draws:
        return True
    last = draws[max(draws)]
    d = datetime.datetime.strptime(last["date"], "%Y-%m-%d") + datetime.timedelta(days=7 * (no - last["no"]), hours=21, minutes=30)
    return kst_now().replace(tzinfo=None) >= d


def update():
    """새 회차를 받는다. 성공하면 True, 사이트 오류로 멈추면 False(받은 것까지는 저장)."""
    draws = load()
    no = max(draws) + 1 if draws else 1
    new, ok = 0, True
    while True:
        if not drawn_yet(draws, no):
            print(f"{no}회는 아직 추첨 전입니다.")
            break
        try:
            d = fetch(no)
        except FetchError as e:
            print(e)
            ok = False
            break
        if d is None:
            break
        validate(d)
        draws[no] = d
        new += 1
        if new % 50 == 0:
            print(f"  {no}회까지 받음")
            save(draws)
        no += 1
        time.sleep(0.12)
    out = save(draws)
    print(f"{kst_now():%Y-%m-%d %H:%M} 새로 받은 회차 {new}개 · 전체 {len(out)}회 (최신 {out[-1]['no']}회 {out[-1]['date']})")
    return ok


APP_NAME = "로또 추첨기"
PWA_HEAD = """<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icon-192.png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="로또 추첨기">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">"""

SW = """// 오프라인에서도 열리도록 앱 파일을 보관한다. 화면(index.html)은 인터넷이 되면 늘 새로 받는다.
const CACHE = "lotto-__VER__";
const FILES = ["./", "index.html", "manifest.webmanifest", "icon-192.png", "icon-512.png", "icon-maskable-512.png", "apple-touch-icon.png"];
self.addEventListener("install", e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting())); });
self.addEventListener("activate", e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", e => {
  const req = e.request; if (req.method !== "GET" || new URL(req.url).origin !== location.origin) return;
  if (req.mode === "navigate" || req.url.endsWith("index.html") || req.url.endsWith("/")) {
    e.respondWith(fetch(req).then(r => { const cp = r.clone(); caches.open(CACHE).then(c => c.put("index.html", cp)); return r; })
      .catch(() => caches.match("index.html")));
    return;
  }
  e.respondWith(caches.match(req).then(r => r || fetch(req)));
});
"""


def build_web(html, updated):
    """휴대폰 홈 화면 앱(PWA)용 파일을 docs/ 에 만든다. GitHub Pages 가 이 폴더를 보여 준다."""
    import shutil
    out = os.path.join(HERE, "docs")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as f:
        f.write(html.replace("<!--__PWA_HEAD__-->", PWA_HEAD))
    manifest = {"name": "로또 6/45 추첨기", "short_name": APP_NAME, "lang": "ko", "start_url": "./", "scope": "./",
                "display": "standalone", "orientation": "portrait", "background_color": "#0f1830", "theme_color": "#0f1830",
                "description": "구슬 추첨 · 역대 당첨 번호 · 내 번호 확인 (개인용 도구)",
                "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
                          {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"},
                          {"src": "icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]}
    with open(os.path.join(out, "manifest.webmanifest"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)
    with open(os.path.join(out, "sw.js"), "w", encoding="utf-8") as f:
        f.write(SW.replace("__VER__", updated.replace(" ", "_").replace(":", "")))
    for n in ("icon-192.png", "icon-512.png", "icon-maskable-512.png", "apple-touch-icon.png"):
        shutil.copy(os.path.join(HERE, "src", "icons", n), os.path.join(out, n))
    with open(os.path.join(out, "robots.txt"), "w", encoding="utf-8") as f:
        f.write("User-agent: *\nDisallow: /\n")
    open(os.path.join(out, ".nojekyll"), "w").close()
    print("만듦: docs/ (휴대폰 앱)")


def build():
    with open(DATA, encoding="utf-8") as f:
        data = f.read()
    tpl = open(os.path.join(HERE, "src", "template.html"), encoding="utf-8").read()
    font = open(os.path.join(HERE, "src", "font.css"), encoding="utf-8").read()
    html = tpl.replace("/*__FONT__*/", font).replace("__DRAWS_JSON__", data.replace("</", "<\\/"))
    out = os.path.join(HERE, "로또추첨기.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    print("만듦:", out)
    build_web(html, json.loads(data)["updated"])


if __name__ == "__main__":
    if "--check" in sys.argv:   # 사이트에 닿는지만 확인(가장 최근 회차를 받아 저장된 값과 비교)
        draws = load(); last = max(draws)
        try:
            d = fetch(last, tries=2)
        except FetchError as e:
            print("연결 실패:", e); sys.exit(1)
        same = d is not None and d["n"] == draws[last]["n"] and d["b"] == draws[last]["b"]
        print(f"연결 확인: {last}회 {'일치' if same else '불일치'}", d and d["n"], d and d["b"])
        sys.exit(0 if same else 1)
    ok = True
    if "--build" not in sys.argv:
        ok = update()
    build()
    sys.exit(0 if ok else 1)
