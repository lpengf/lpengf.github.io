#!/usr/bin/env python3
"""Build the static journal into site/ using only the Python standard library."""
from pathlib import Path
from datetime import date
from html import escape
from urllib.parse import urlsplit
import json
import re
import shutil
import tempfile

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "site"
MARKER = ".journal-build"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def inline(text):
    # Escape first. Only HTTP(S) links are rendered as links.
    text = escape(text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    def link(match):
        label, url = match.groups()
        if urlsplit(url).scheme.lower() not in ("http", "https"):
            return label
        return f'<a href="{url}" rel="noopener noreferrer">{label}</a>'
    return re.sub(r"\[([^\]]+)\]\(([^\s)]+)\)", link, text)


def markdown(text):
    result, paragraph, items, code = [], [], [], None
    def flush():
        if paragraph:
            result.append("<p>" + inline(" ".join(paragraph)) + "</p>")
            paragraph.clear()
        if items:
            result.append("<ul>" + "".join("<li>" + inline(i) + "</li>" for i in items) + "</ul>")
            items.clear()
    for line in text.splitlines():
        if line.startswith("```"):
            if code is None:
                flush()
                code = []
            else:
                result.append("<pre><code>" + escape("\n".join(code)) + "</code></pre>")
                code = None
        elif code is not None:
            code.append(line)
        elif not line.strip():
            flush()
        elif re.match(r"^#{1,6} ", line):
            flush()
            level = len(line) - len(line.lstrip("#"))
            result.append(f"<h{level}>" + inline(line[level + 1:]) + f"</h{level}>")
        elif line.startswith("- "):
            if paragraph:
                flush()
            items.append(line[2:])
        else:
            if items:
                flush()
            paragraph.append(line.strip())
    if code is not None:
        raise ValueError("代码块缺少结束标记")
    flush()
    return "\n".join(result)


def read_post(path):
    raw = path.read_text(encoding="utf-8")
    if not raw.startswith("---\n") or "\n---\n" not in raw[4:]:
        raise ValueError(f"{path}: 缺少文章元数据")
    header, body = raw[4:].split("\n---\n", 1)
    meta = {}
    for line in header.splitlines():
        key, sep, value = line.partition(":")
        if not sep or key.strip() in meta:
            raise ValueError(f"{path}: 无效元数据 {line}")
        meta[key.strip()] = value.strip()
    for key in ("title", "date", "summary"):
        if not meta.get(key):
            raise ValueError(f"{path}: 缺少 {key}")
    date.fromisoformat(meta["date"])
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", path.stem):
        raise ValueError(f"{path}: 文件名请使用小写英文、数字和连字符")
    return meta, body


def main():
    config = read_json(ROOT / "config/site.json")
    template = (ROOT / "templates/page.html").read_text(encoding="utf-8")
    sections = config["sections"]
    with tempfile.TemporaryDirectory(dir=ROOT, prefix=".build-") as temporary:
        out = Path(temporary)
        shutil.copytree(ROOT / "assets", out / "assets")
        (out / ".nojekyll").touch()
        def page(path, section, title, content, base=""):
            nav = "".join(
                f'<a href="{base}{escape(s["path"])}"' +
                (' aria-current="page"' if key == section else '') +
                f'>{escape(s["name"])}</a>' for key, s in sections.items()
            )
            values = {"base": base, "section": section, "title": escape(title + " · " + config["title"]),
                      "nav": nav, "content": content}
            html = re.sub(r"{{(\w+)}}", lambda m: values[m[1]], template)
            target = out / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(html, encoding="utf-8")
        for key, section in sections.items():
            posts = []
            for category, label in section["categories"].items():
                folder = ROOT / "docs" / key / category
                for source in sorted(folder.glob("*.md")):
                    if source.name.startswith("_"):
                        continue
                    meta, body = read_post(source)
                    url = f"posts/{key}/{category}/{source.stem}/index.html"
                    article = (f'<article><a href="../../../../{escape(section["path"])}">← 返回栏目</a>'
                               f'<p class="meta">{escape(meta["date"])} · {escape(label)}</p>'
                               f'<h1>{escape(meta["title"])}</h1>{markdown(body)}</article>')
                    page(url, key, meta["title"], article, "../../../../")
                    posts.append((meta, category, label, url, body))
            posts.sort(key=lambda p: p[0]["date"], reverse=True)
            tags = '<button class="tag active" data-filter="" aria-pressed="true">全部</button>'
            tags += "".join(f'<button class="tag" data-filter="{escape(c)}" aria-pressed="false">{escape(n)}</button>'
                            for c, n in section["categories"].items())
            cards = "".join(
                f'<a class="card" data-category="{escape(c)}" href="{escape(url)}">'
                f'<div class="meta">{escape(m["date"])} · {escape(label)}</div>'
                f'<h3>{escape(m["title"])}</h3><p>{escape(m["summary"])}</p></a>'
                for m, c, label, url, body in posts)
            features = ""
            for feature in section.get("features", []):
                if not re.fullmatch(r"[a-z0-9-]+", feature):
                    raise ValueError("无效功能名称")
                info = read_json(ROOT / "features" / (feature + ".json"))
                markup = (ROOT / "features" / (feature + ".html")).read_text(encoding="utf-8")
                url = f"tools/{feature}.html"
                page(url, key, info["title"], f'<a href="../{escape(section["path"])}">← 返回栏目</a>'
                     f'<h1>{escape(info["title"])}</h1><p>{escape(info["description"])}</p>{markup}', "../")
                features += (f'<a class="feature" href="{url}"><h3>{escape(info["title"])}</h3>'
                             f'<p>{escape(info["description"])}</p></a>')
            content = (f'<section class="hero"><div class="eyebrow">LEARNING JOURNAL</div>'
                       f'<h1>{escape(section["name"])}</h1><p>{escape(section["description"])}</p></section>'
                       f'<section><h2>学习日志</h2><div class="tools"><input id="search" type="search" '
                       f'aria-label="搜索日志" placeholder="搜索日志…"></div><div class="tags">{tags}</div>'
                       f'<div class="cards">{cards}</div><p id="empty" hidden>暂无匹配日志。</p></section>')
            if features:
                content += f'<section><h2>学习工具</h2><div class="feature-grid">{features}</div></section>'
            page(section["path"], key, section["name"], content)
        (out / MARKER).write_text("Generated by scripts/build.py\n", encoding="utf-8")
        if DIST.exists():
            if not (DIST / MARKER).is_file():
                raise ValueError("site 已存在且不是本项目生成的目录，请先移走")
            shutil.rmtree(DIST)
        shutil.copytree(out, DIST)
    print(f"Built {DIST}")


if __name__ == "__main__":
    main()
