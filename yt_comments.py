"""YouTube 검색 + 댓글 수집 -> xlsx.
  search : python yt_comments.py search "검색어" [-n 20]            -> 후보 목록(JSON)
  collect: python yt_comments.py collect URL_OR_ID ... [-o 폴더] [--max N]  -> 영상별 xlsx + 요약 xlsx
"""
import argparse, json, os, re, subprocess, sys, tempfile
import pandas as pd
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

DEFAULT_OUT = os.path.join(os.getcwd(), "yt_comments_out")  # -o 로 바꿀 수 있음

def ytdlp(*a):
    return subprocess.run(["yt-dlp", *a], capture_output=True, text=True, encoding="utf-8")

def vid(s):
    m = re.search(r"(?:v=|shorts/|youtu\.be/)([\w-]{11})", s)
    return m.group(1) if m else s

def search(q, n):
    r = ytdlp("--flat-playlist", "-J", f"ytsearch{n}:{q}")
    d = json.loads(r.stdout)
    out = [{"id": e["id"], "title": e.get("title"), "channel": e.get("channel"),
            "views": e.get("view_count"), "duration": e.get("duration"),
            "url": f"https://www.youtube.com/watch?v={e['id']}"} for e in d["entries"]]
    print(json.dumps(out, ensure_ascii=False, indent=1))

def collect(urls, outdir, mx):
    os.makedirs(outdir, exist_ok=True)
    rows = []
    for u in urls:
        i = vid(u)
        with tempfile.TemporaryDirectory() as t:
            args = ["--skip-download", "--write-comments", "-o", os.path.join(t, "%(id)s")]
            args += ["--extractor-args", f"youtube:max_comments={mx}"]
            r = ytdlp(*args, f"https://www.youtube.com/watch?v={i}")
            p = os.path.join(t, i + ".info.json")
            if not os.path.exists(p):
                print(f"FAIL {i}: {r.stderr.strip()[-200:]}"); continue
            d = json.load(open(p, encoding="utf8"))
        c = d.get("comments") or []
        df = pd.DataFrame([{"작성자": x["author"], "댓글": x["text"], "좋아요": x["like_count"],
                            "작성시각": pd.to_datetime(x.get("timestamp"), unit="s"),
                            "답글여부": x["parent"] != "root"} for x in c])
        f = os.path.join(outdir, f"{i}_comments.xlsx")
        with pd.ExcelWriter(f, engine="openpyxl") as w:
            df.to_excel(w, index=False, sheet_name="댓글")
            for col, wd in zip("ABCDE", (20, 80, 10, 20, 10)):
                w.sheets["댓글"].column_dimensions[col].width = wd
        rows.append({"영상ID": i, "제목": d["title"], "채널": d.get("channel"), "URL": d["webpage_url"],
                     "조회수": d.get("view_count"), "게시일": d.get("upload_date"),
                     "표시댓글수": d.get("comment_count"), "수집댓글수": len(df), "파일": os.path.basename(f)})
        print(f"OK {i} {len(df)}/{d.get('comment_count')} {d['title']}")
    if rows:
        sp = os.path.join(outdir, "요약.xlsx")
        new = pd.DataFrame(rows)
        if os.path.exists(sp):
            new = pd.concat([pd.read_excel(sp), new]).drop_duplicates("영상ID", keep="last")
        new.to_excel(sp, index=False)
        print("summary:", sp)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search"); s.add_argument("q"); s.add_argument("-n", type=int, default=20)
    c = sub.add_parser("collect"); c.add_argument("urls", nargs="+")
    c.add_argument("-o", default=DEFAULT_OUT); c.add_argument("--max", default="all")
    a = ap.parse_args()
    search(a.q, a.n) if a.cmd == "search" else collect(a.urls, a.o, a.max)
