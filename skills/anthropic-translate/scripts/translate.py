"""Project-only reader, draft checker and renderer. Translation is done by Codex."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

from anthropic_source import FEED, SLUG, article_source, catalog, page_url

WORK = Path(".translation-work")
OUTPUT = Path("engineering")
SKILL_DIR = Path(__file__).resolve().parents[1]
GLOSSARY = SKILL_DIR / "references" / "glossary.json"
NAMES = ("zh.md", "bilingual.md")
LINK = re.compile(r"\]\(([^)\n]+)\)")
INLINE = re.compile(r"(`+)(.+?)\1")
VERSION = re.compile(r"(?<![a-zA-Z0-9_.])\d+(?:[.]\d+)*(?:%|[×x])?(?![a-zA-Z0-9_])")
IDENTIFIER = re.compile(r"(?<![a-zA-Z0-9_])(?:claude-[a-z0-9]+(?:-[a-z0-9]+)*|claude\.ai)(?![a-zA-Z0-9_])")
SUP_OR_SUB = re.compile(r"<(sup|sub)>(\d+)</\1>")


def read_json(path):
    def unique(pairs):
        out = {}
        for key, value in pairs:
            if key in out:
                raise ValueError(f"{path} 中键 {key} 重复。")
            out[key] = value
        return out
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)


def write_json(path, value):
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def present(slug):
    return {name for name in NAMES if (OUTPUT / slug / name).is_file()
            and (OUTPUT / slug / name).stat().st_size}


def list_untranslated():
    articles = catalog()
    todo = [a for a in articles if len(present(a["slug"])) < 2]
    write_json(WORK / "catalog.json", todo)
    print(f"Engineering 共 {len(articles)} 篇，待翻译或补齐 {len(todo)} 篇。")
    for i, a in enumerate(todo, 1):
        missing = sorted(set(NAMES) - present(a["slug"]))
        suffix = "缺 " + missing[0] if len(missing) == 1 else "未译"
        print(f"{i}. {a['date']}  [{a['title']}]({a['url']})  {suffix}")


def prepare(value):
    if value.isdecimal():
        pending = read_json(WORK / "catalog.json")
        n = int(value)
        if not 1 <= n <= len(pending):
            raise ValueError("该编号不在最近一次候选清单中。")
        value = pending[n-1]["url"]
    url = page_url(value)
    if url == FEED:
        return list_untranslated()
    doc = article_source(url)
    key = hashlib.sha256(json.dumps(doc, sort_keys=True).encode()).hexdigest()[:12]
    work = WORK / doc["slug"] / key
    if not (work / "source.json").exists():
        write_json(work / "source.json", doc)
    print(f"{doc['blocks'][0]['en']} · {doc['date']}")
    print(f"工作目录 {work}")
    print(f"共 {len(doc['blocks'])} 个内容块，已有版本 {sorted(present(doc['slug'])) or '无'}")


def glossary():
    data = read_json(GLOSSARY)
    groups = data.get("groups") if isinstance(data, dict) else None
    if not isinstance(groups, dict) or not groups:
        raise ValueError("Skill 词库缺少有效的 groups。")
    rows = {}
    for topic, entries in groups.items():
        if not isinstance(entries, dict) or not entries:
            raise ValueError(f"词库分组无效 {topic}")
        for term, entry in entries.items():
            if not term.strip() or term != term.strip() or not isinstance(entry, dict):
                raise ValueError(f"词库条目格式错误 {topic} / {term}")
            if term.casefold() in rows:
                raise ValueError(f"词库有重复词条 {term}")
            category, note = entry.get("rule"), entry.get("note")
            target = entry.get("target") if category == "译法" else term
            if category not in ("专名", "保留", "译法") or not all(
                isinstance(v, str) and v.strip() for v in (target, note)
            ):
                raise ValueError(f"请检查 {term} 的 rule、note 和译法 target。")
            if category != "译法" and "target" in entry:
                raise ValueError(f"{term} 按原文保留，无需设置 target。")
            suffix = r"(?:es|s)?" if category != "专名" else ""
            pattern = re.compile(r"(?<![a-z0-9_])" + re.escape(term) + suffix + r"(?![a-z0-9_])", re.I)
            rows[term.casefold()] = (category, term, target, note, pattern)
    return list(rows.values())


def load_draft(work):
    if work.is_absolute() or work.parent.parent != WORK or not re.fullmatch(SLUG, work.parent.name):
        raise ValueError("请使用 prepare 输出的相对工作目录。")
    doc = read_json(work / "source.json")
    if doc["slug"] != work.parent.name or page_url(doc["url"]).split("/")[-1] != doc["slug"]:
        raise ValueError("工作目录与原文路径不符。")
    expected = {b["id"] for b in doc["blocks"] if "id" in b}
    zh = {}
    for file in sorted(work.glob("zh-*.json")):
        batch = read_json(file)
        if not isinstance(batch, dict):
            raise ValueError(f"{file} 应为段落 ID 到中文的 JSON 对象。")
        for k, v in batch.items():
            if k not in expected or k in zh or not isinstance(v, str) or not v.strip():
                raise ValueError(f"{file} 的段落 {k} 多余、重复或为空。")
            zh[k] = v.strip()
    return doc, zh


def show_batch(doc, zh, size):
    todo = [b for b in doc["blocks"] if "id" in b and b["id"] not in zh]
    print(f"剩余 {len(todo)} 个待译块。")
    if not todo:
        return
    batch = todo[:size]
    original = "\n".join(b["en"] for b in batch)
    for category, term, target, note, pattern in glossary():
        if pattern.search(original):
            print(f"{category}  {term} → {target}  {note}")
    print(json.dumps({b["id"]: b["en"] for b in batch}, ensure_ascii=False, indent=2))


def prose(s):
    return LINK.sub("]()", INLINE.sub("", s))


def shape(s):
    return [len(re.findall(r"(?<!\\)\|", row)) for row in s.splitlines()]


def check(doc, zh):
    rules = glossary()
    errors, notices = [], []
    for b in doc["blocks"]:
        if "id" not in b:
            continue
        key, en = b["id"], b["en"]
        if key not in zh:
            errors.append(f"{key} 缺少译文")
            continue
        cn = zh[key]
        if re.search(r"[\u4e00-\u9fff]", cn) is None and len(en.split()) > 4:
            notices.append(f"{key} 未检测到中文，请检查是否漏译")
        if Counter(LINK.findall(en)) != Counter(LINK.findall(cn)):
            errors.append(f"{key} 链接地址有变化")
        if Counter(INLINE.findall(en)) != Counter(INLINE.findall(cn)):
            errors.append(f"{key} 行内代码有变化")
        if SUP_OR_SUB.findall(en) != SUP_OR_SUB.findall(cn):
            errors.append(f"{key} 上下标数字有变化")
        if b["kind"] == "table":
            if shape(en) != shape(cn) or en.splitlines()[1] != cn.splitlines()[1]:
                errors.append(f"{key} 表格的行列或分隔线有变化")
        elif "\n\n" in cn:
            errors.append(f"{key} 单个段落里出现空行")
        orig, trans = prose(en), prose(cn)
        if b["kind"] == "table":
            header = orig.splitlines()[0]
            if header == trans.splitlines()[0] and any(
                rule == "译法" and pattern.search(header)
                for rule, _, _, _, pattern in rules
            ):
                errors.append(f"{key} 英文表头含词库待译词，请翻译表头并保留专名")
        if Counter(IDENTIFIER.findall(orig)) != Counter(IDENTIFIER.findall(trans)):
            errors.append(f"{key} 模型 ID、命令名或域名有变化")
        orig, trans = IDENTIFIER.sub("", orig), IDENTIFIER.sub("", trans)
        if Counter(VERSION.findall(orig)) != Counter(VERSION.findall(trans)):
            notices.append(f"{key} 核对数值、比例和版本")
        for category, term, target, _, pattern in rules:
            found = pattern.findall(orig)
            if not found:
                continue
            if category == "专名":
                # Model versions must stay associated with the correct name.
                names = re.findall(pattern.pattern + r"(?:[ \t]+\d+(?:\.\d+)*)?", orig, re.I)
                for name in sorted(set(names)):
                    required = target + name[len(term):]
                    if not re.search(r"(?<![a-zA-Z0-9_])" + re.escape(required) +
                                     r"(?![a-zA-Z0-9_]|\.\d)", trans):
                        errors.append(f"{key} 专名或版本须保留 {required}")
            elif category == "保留":
                if not re.search(r"(?<![a-zA-Z0-9_])" + re.escape(target) + r"(?![a-zA-Z0-9_])", trans):
                    notices.append(f"{key} 核对保留词 {target}，若作普通动词可按句意翻译")
            elif target not in trans:
                notices.append(f"{key} 核对 {term} 的译法「{target}」")
    for msg in notices:
        print("复核", msg)
    if errors:
        raise ValueError(f"{len(errors)} 项检查不通过\n" + "\n".join(errors[:25]))
    print(f"已对齐 {len(zh)} 个翻译块，另有 {len(notices)} 条上下文提示。")


def quote(text):
    return "\n".join("> " + line for line in text.splitlines())


def markdown(doc, zh, bilingual):
    def display(block):
        kind, en = block["kind"], block["en"]
        if "id" not in block:
            return en
        cn = zh[block["id"]]
        if kind == "list":
            return block["prefix"] + cn + ("<br>" + en if bilingual else "")
        if kind == "title":
            cn = "# " + cn
        if re.fullmatch("h[1-6]", kind):
            cn = "#" * max(2, int(kind[1])) + " " + cn
        if kind == "blockquote":
            cn = quote(cn)
        if kind == "caption":
            cn = "*" + cn + "*"
        return cn + ("\n\n" + quote(en) if bilingual else "")

    title, *body = doc["blocks"]
    switch = "[纯中文版](zh.md)" if bilingual else "[中英对照](bilingual.md)"
    byline = "、".join(doc["authors"]) or "Anthropic Engineering"
    meta = (f"{byline} · {doc['date']} · [英文原文]({doc['url']}) · 非官方译文\n\n"
            f"[返回译库](../../README.md) · {switch}")
    parts = [display(title), meta, "---", *(display(b) for b in body)]
    return "\n\n".join(parts) + "\n"


def render(work, doc, zh):
    check(doc, zh)
    target = OUTPUT / doc["slug"]
    if OUTPUT.is_symlink() or target.is_symlink():
        raise ValueError("输出目录为符号链接，请核对。")
    results = {n: markdown(doc, zh, n == "bilingual.md") for n in NAMES}
    if any((target/n).is_symlink() or ((target/n).exists() and
           (target/n).read_text(encoding="utf-8") != results[n]) for n in NAMES):
        target = work / "preview"
        print("保留已有译文。新版仅写入预览目录，请先比较差异。")
    target.mkdir(parents=True, exist_ok=True)
    for name, text in results.items():
        path = target / name
        if not path.exists() or path.read_text(encoding="utf-8") != text:
            path.write_text(text, encoding="utf-8")
        print(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("list")
    commands.add_parser("prepare").add_argument("url_or_number")
    for name in ("next", "check", "render"):
        p = commands.add_parser(name)
        p.add_argument("work", type=Path)
        if name == "next":
            p.add_argument("--size", type=int, default=12)
    args = parser.parse_args()
    readme = Path("README.md")
    if not readme.is_file() or not re.match(r"# +anthropic-zh(?:\s|$)", readme.read_text(encoding="utf-8-sig")):
        raise ValueError("请从 anthropic-zh 译库根目录运行，README.md 首行应以 # anthropic-zh 开头。")
    if args.action == "list":
        return list_untranslated()
    if args.action == "prepare":
        return prepare(args.url_or_number)
    doc, zh = load_draft(args.work)
    if args.action == "next":
        show_batch(doc, zh, args.size)
    elif args.action == "check":
        check(doc, zh)
    else:
        render(args.work, doc, zh)


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as err:
        sys.exit("官网读取失败 " + err.stderr.decode(errors="replace").strip())
    except (ValueError, OSError, KeyError, TypeError, IndexError) as err:
        sys.exit(f"未完成：{err}")
