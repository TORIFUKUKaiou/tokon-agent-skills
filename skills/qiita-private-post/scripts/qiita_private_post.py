"""Qiita 記事の下書き（md）を1本、Qiita に限定共有で投稿する。

使い方（Python 3.14 以上。標準ライブラリだけで動く。python3 でも uv run でもよい）:

    python3 qiita_private_post.py check <md>
    python3 qiita_private_post.py post  <md> --yes

- check: 投稿はしない。タイトル、タグ、本文の文字数、画像の置き換え、要確認の文字列を JSON で出す。
- post : 限定共有（private: true）で投稿し、返ってきた URL を md の frontmatter に qiita_url として書き戻す。

トークンは macOS のキーチェーン（サービス名 qiita-token）からその場で取り出す。値は出力しない（macOS 限定）。
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

API_URL = "https://qiita.com/api/v2/items"
KEYCHAIN_SERVICE = "qiita-token"
# タグを特定できないときの既定のタグ。Qiita の作成の API ではタグが必須。
FALLBACK_TAG = "闘魂連鎖"
MAX_TAGS = 5

IMAGE_MD = re.compile(r"!\[([^\]]*)\]\(\s*([^)\s]+)(?:\s+\"[^\"]*\")?\s*\)")
IMAGE_HTML = re.compile(r"<img\b[^>]*\bsrc=[\"']([^\"']+)[\"'][^>]*>", re.IGNORECASE)

# 投稿前のレビューの手がかり。見つかっても自動では止めない（判断はレビューする側）。
SUSPICIOUS = {
    "aws_access_key": re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
    "slack_token": re.compile(r"\bxox[abposr]-[0-9A-Za-z-]{10,}"),
    "github_token": re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr|github_pat)_[0-9A-Za-z_]{20,}"),
    "private_key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "aws_account_id": re.compile(r"(?<![0-9])[0-9]{12}(?![0-9])"),
    "email": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    "ipv4": re.compile(r"\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b"),
}


class Stop(Exception):
    """投稿を止める理由。"""


# ---- 読み取り ----


def split_frontmatter(text: str) -> tuple[list[str] | None, str]:
    """先頭の --- で囲まれた frontmatter の行と、残りの本文に分ける。なければ (None, text)。"""
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        return None, text
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return [l.rstrip("\r\n") for l in lines[1:i]], "".join(lines[i + 1 :])
    return None, text


def unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def fm_value(fm: list[str], key: str) -> tuple[str | None, list[str]]:
    """key: の値（同じ行）と、そのあとに続く「- 項目」の行を返す。"""
    for i, line in enumerate(fm):
        m = re.match(rf"^{re.escape(key)}\s*:\s*(.*)$", line)
        if not m:
            continue
        items = []
        for nxt in fm[i + 1 :]:
            im = re.match(r"^\s*-\s+(.*)$", nxt)
            if im:
                items.append(unquote(im.group(1)))
            elif nxt.strip() == "":
                continue
            else:
                break
        return m.group(1).strip(), items
    return None, []


def read_title(fm: list[str] | None, body: str) -> tuple[str, str]:
    """タイトルと、タイトルの扱いを決めたあとの本文を返す。"""
    first_h1 = re.match(r"^\s*#\s+(.+?)\s*#*\s*$", body.lstrip("\n").split("\n", 1)[0])
    title = None
    if fm is not None:
        value, _ = fm_value(fm, "title")
        if value:
            title = unquote(value)
    if title is None and first_h1:
        title = first_h1.group(1).strip()
    if not title:
        raise Stop("タイトルを特定できない（frontmatter の title も、本文の最初の # 見出しもない）")
    # 先頭の # 見出しがタイトルと同じなら、本文から除く
    if first_h1 and first_h1.group(1).strip() == title:
        stripped = body.lstrip("\n")
        body = stripped.split("\n", 1)[1] if "\n" in stripped else ""
    return title, body.lstrip("\n")


def read_tags(fm: list[str] | None) -> tuple[list[str], bool]:
    """タグの一覧と、代わりのタグを使ったかどうかを返す。"""
    tags: list[str] = []
    if fm is not None:
        value, items = fm_value(fm, "tags")
        if items:
            tags = items
        elif value:
            v = value.strip()
            if v.startswith("[") and v.endswith("]"):
                tags = [unquote(t) for t in v[1:-1].split(",")]
            else:
                tags = unquote(v).split()
    seen: list[str] = []
    for t in (t.strip().lstrip("#") for t in tags):
        if t and t not in seen:
            seen.append(t)
    if not seen:
        return [FALLBACK_TAG], True
    return seen[:MAX_TAGS], False


def replace_images(body: str) -> tuple[str, list[str]]:
    """ローカルの画像の参照を目印に置き換える。http(s) の画像はそのまま。"""
    replaced: list[str] = []

    def is_remote(src: str) -> bool:
        return src.startswith(("http://", "https://"))

    def md(m: re.Match) -> str:
        src = m.group(2)
        if is_remote(src):
            return m.group(0)
        replaced.append(src)
        return f"【TODO：画像 {src}】"

    def html(m: re.Match) -> str:
        src = m.group(1)
        if is_remote(src):
            return m.group(0)
        replaced.append(src)
        return f"【TODO：画像 {src}】"

    body = IMAGE_MD.sub(md, body)
    body = IMAGE_HTML.sub(html, body)
    return body, replaced


def scan(body: str) -> list[dict]:
    hits = []
    for n, line in enumerate(body.splitlines(), 1):
        for kind, pattern in SUSPICIOUS.items():
            for m in pattern.finditer(line):
                hits.append({"line": n, "kind": kind, "text": m.group(0)})
    return hits


def load(md_path: Path) -> dict:
    path = md_path.resolve()
    if not path.is_file():
        raise Stop(f"ファイルがない: {md_path}")
    text = path.read_text(encoding="utf-8")
    fm, rest = split_frontmatter(text)
    if fm is not None:
        url, _ = fm_value(fm, "qiita_url")
        if url:
            raise Stop(f"投稿済み（frontmatter に qiita_url がある: {unquote(url)}）。更新はしない")
    title, body = read_title(fm, rest)
    tags, fallback = read_tags(fm)
    body, images = replace_images(body)
    return {
        "path": str(path),
        "text": text,
        "title": title,
        "tags": tags,
        "fallback_tag": fallback,
        "body": body,
        "images": images,
        "suspicious": scan(body),
    }


# ---- 書き戻し ----


def write_back(path: Path, text: str, url: str) -> None:
    line = f"qiita_url: {url}"
    fm, rest = split_frontmatter(text)
    if fm is None:
        new = f"---\n{line}\n---\n\n{text}"
    else:
        new = "---\n" + "\n".join(fm + [line]) + "\n---\n" + rest
    path.write_text(new, encoding="utf-8")


# ---- 投稿 ----


def token() -> str:
    try:
        out = subprocess.run(
            ["security", "find-generic-password", "-s", KEYCHAIN_SERVICE, "-w"],
            check=True,
            capture_output=True,
            text=True,
        )
    except (subprocess.CalledProcessError, FileNotFoundError):
        raise Stop(
            f"キーチェーンにトークンがない（サービス名 {KEYCHAIN_SERVICE}）。"
            f'ユーザーが security add-generic-password -U -a "$USER" -s {KEYCHAIN_SERVICE} -w で入れる'
        ) from None
    value = out.stdout.strip()
    if not value:
        raise Stop("キーチェーンのトークンが空")
    return value


def post(article: dict) -> dict:
    payload = {
        "title": article["title"],
        "body": article["body"],
        "tags": [{"name": t, "versions": []} for t in article["tags"]],
        "private": True,
        "tweet": False,
    }
    req = urllib.request.Request(
        API_URL,
        data=json.dumps(payload).encode("utf-8"),
        method="POST",
        headers={
            "Authorization": f"Bearer {token()}",
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as res:
            return json.loads(res.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:500]
        raise Stop(f"Qiita API がエラーを返した: {e.code} {detail}") from None


def summary(article: dict) -> dict:
    return {
        "path": article["path"],
        "title": article["title"],
        "tags": article["tags"],
        "fallback_tag": article["fallback_tag"],
        "body_chars": len(article["body"]),
        "images_replaced": article["images"],
        "suspicious": article["suspicious"],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check").add_argument("md", type=Path)
    p = sub.add_parser("post")
    p.add_argument("md", type=Path)
    p.add_argument("--yes", action="store_true", help="ユーザーの了承を得たことを示す（ないと投稿しない）")
    args = parser.parse_args()

    try:
        article = load(args.md)
        if args.command == "check":
            print(json.dumps(summary(article), ensure_ascii=False, indent=2))
            return 0
        if not args.yes:
            raise Stop("--yes がない。check の結果をユーザーに示し、了承を得てから --yes を付けて実行する")
        result = post(article)
        url = result.get("url")
        if not url:
            raise Stop("投稿の結果に url がない")
        write_back(Path(article["path"]), article["text"], url)
        print(json.dumps({"url": url, "id": result.get("id"), "private": result.get("private"),
                          "written_back": article["path"]}, ensure_ascii=False, indent=2))
        return 0
    except Stop as e:
        print(f"中止: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
