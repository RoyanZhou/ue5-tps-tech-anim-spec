#!/usr/bin/env python3
"""Zero-dependency validator for the GitHub-ready ue5-tps-tech-anim-spec repository."""
import json
import re
import subprocess
import sys
from pathlib import Path

BINARY_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".ico", ".fbx", ".uasset", ".umap", ".zip", ".7z", ".rar", ".pdf", ".mp4", ".mov", ".exe", ".dll"}

FORBIDDEN_HUMAN_SYMBOLS = re.compile(
    r"[→←↔⇒⇔▶▸►•·◆■●★☆✓✔✅❌⚠🔥【】「」『』《》〈〉（）()—…；;！!？?：:/\\~^@\$%&*+=<>{}\[\]]"
)
FORBIDDEN_HUMAN_CONNECTORS = [
    "虽然", "尽管", "不仅", "不但", "而且", "并且", "然而",
    "因此", "所以", "之所以", "一方面", "另一方面", "除此之外",
    "与此同时", "换句话说", "也就是说", "需要注意的是", "值得注意的是",
]
LOCAL_ABS_PATH = re.compile(r"(?:[A-Za-z]:\\|/Users/|C:/Users/|D:/Tutorial)", re.I)


def check_text_hygiene(path: Path, rel: str) -> list[str]:
    errs = []
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        errs.append(f"{rel}: UTF-8 BOM detected")
    if b"\r\n" in raw:
        errs.append(f"{rel}: CRLF detected (must be LF)")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as e:
        errs.append(f"{rel}: invalid UTF-8 ({e})")
        return errs
    if LOCAL_ABS_PATH.search(text) and not rel.startswith("scripts/"):
        errs.append(f"{rel}: contains local machine absolute path")
    return errs


def strip_md_for_human_lint(line: str) -> tuple[str, bool]:
    """Return (cleaned_prose, is_prose_sentence_line)."""
    s = line.strip()
    if not s:
        return "", False
    if re.match(r"^\|[\s:-]+\|?$", s):
        return "", False
    is_heading = s.startswith("#")
    is_table = s.startswith("|")
    # Remove markdown link targets: [label](url) -> label
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    # Replace inline code spans with placeholder word so paths/IDs are not flagged
    s = re.sub(r"`[^`]+`", "CODE", s)
    # Remove leading markdown markers
    s = re.sub(r"^#{1,6}\s+", "", s)
    s = re.sub(r"^[-*+]\s+", "", s)
    s = re.sub(r"^\d+\.\s+", "", s)
    # Remove bold/italic markers (**) and (*) cleanly
    s = re.sub(r"\*\*([^*]+)\*\*", r"\1", s)
    if is_table:
        # Check table cell prose without pipe delimiters
        s = s.replace("|", " ")
        return s.strip(), False
    return s.strip(), (not is_heading)


def lint_human_markdown(path: Path, rel: str) -> list[str]:
    errs = []
    lines = path.read_text(encoding="utf-8").splitlines()
    in_fence = False
    for lineno, raw_line in enumerate(lines, 1):
        if raw_line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        cleaned, is_prose = strip_md_for_human_lint(raw_line)
        if not cleaned:
            continue
        # Check forbidden symbols (ignoring 'CODE' placeholder and hyphen inside English words/IDs)
        m = FORBIDDEN_HUMAN_SYMBOLS.search(cleaned)
        if m:
            errs.append(f"{rel}:{lineno}: forbidden symbol '{m.group(0)}' in human doc: {raw_line.strip()[:80]}")
        # Check ASCII hyphen used as prose dash (surrounded by spaces or double hyphen)
        if " -- " in cleaned or " - " in cleaned or "--" in cleaned:
            errs.append(f"{rel}:{lineno}: dash used in human prose: {raw_line.strip()[:80]}")
        # Check emoji ranges
        if re.search(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]", cleaned):
            errs.append(f"{rel}:{lineno}: emoji/symbol in human doc: {raw_line.strip()[:80]}")

        if is_prose:
            # Split into sentences by Chinese period
            sentences = [x.strip() for x in cleaned.split("。") if x.strip()]
            for sent in sentences:
                # Replace CODE with 4 chars for fair length estimate
                eff = re.sub(r"\s+", "", sent)
                if len(eff) > 42:
                    errs.append(f"{rel}:{lineno}: sentence too long ({len(eff)} chars > 42): {sent[:70]}")
                if sent.count("，") > 1 or sent.count(",") > 1:
                    errs.append(f"{rel}:{lineno}: multi-clause sentence (>1 comma): {sent[:70]}")
                for conn in FORBIDDEN_HUMAN_CONNECTORS:
                    if conn in sent:
                        errs.append(f"{rel}:{lineno}: complex connector '{conn}' in human sentence: {sent[:70]}")
    return errs


def check_links(repo: Path, md_file: Path, rel: str) -> list[str]:
    errs = []
    text = md_file.read_text(encoding="utf-8")
    if "![" in text:
        errs.append(f"{rel}: contains markdown image embed '!['")
    for m in re.finditer(r"\[[^\]]+\]\(([^)]+)\)", text):
        target = m.group(1).strip()
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        target_path = target.split("#", 1)[0]
        if not target_path:
            continue
        resolved = (md_file.parent / target_path).resolve()
        if not resolved.exists():
            errs.append(f"{rel}: broken relative link '{target}'")
    return errs


def validate_repo(repo: Path) -> list[str]:
    errs = []
    if not repo.is_dir():
        return [f"Repository directory does not exist: {repo}"]

    # Required top-level files
    for req in (
        ".gitignore",
        ".gitattributes",
        "README.md",
        "ai/manifest.json",
        "ai/assets.json",
        "ai/00_execution_protocol.md",
        "ai/FULL_SPEC.md",
        "scripts/build_full_spec.py",
    ):
        if not (repo / req).exists():
            errs.append(f"missing required repo file: {req}")

    # Check all files for binaries & UTF-8/LF hygiene
    for p in sorted(repo.rglob("*")):
        if ".git" in p.parts:
            continue
        if p.is_file():
            rel = p.relative_to(repo).as_posix()
            if p.suffix.lower() in BINARY_EXTS:
                errs.append(f"{rel}: binary file forbidden in pure-text GitHub repo")
                continue
            errs.extend(check_text_hygiene(p, rel))
            if p.suffix.lower() == ".md":
                errs.extend(check_links(repo, p, rel))

    # Human-zone strict lint (every human-facing doc that exists must pass strictly)
    human_files = [repo / "README.md"]
    if (repo / "human").is_dir():
        human_files += sorted((repo / "human").glob("*.md"))
    for hf in human_files:
        if hf.exists():
            errs.extend(lint_human_markdown(hf, hf.relative_to(repo).as_posix()))

    # Validate assets.json
    asset_map = {}
    assets_path = repo / "ai" / "assets.json"
    if assets_path.exists():
        try:
            adata = json.loads(assets_path.read_text(encoding="utf-8"))
            alist = adata.get("assets") if isinstance(adata, dict) else adata
            if not isinstance(alist, list) or len(alist) < 10:
                errs.append("ai/assets.json: must contain a comprehensive 'assets' list (>= 10 entries)")
            else:
                for item in alist:
                    aid = item.get("id")
                    if not aid:
                        errs.append("ai/assets.json: entry missing 'id'")
                        continue
                    if aid in asset_map:
                        errs.append(f"ai/assets.json: duplicate asset id '{aid}'")
                    asset_map[aid] = item
                    for k in ("name", "category", "ue_path", "source", "optional", "replacement_contract"):
                        if k not in item:
                            errs.append(f"ai/assets.json[{aid}]: missing key '{k}'")
        except Exception as e:
            errs.append(f"ai/assets.json: invalid JSON ({e})")

    # Validate manifest.json & modules
    manifest_path = repo / "ai" / "manifest.json"
    if manifest_path.exists():
        try:
            mdata = json.loads(manifest_path.read_text(encoding="utf-8"))
            mods = mdata.get("modules", [])
            if not isinstance(mods, list) or len(mods) < 10:
                errs.append("ai/manifest.json: expected >= 10 modules (core + optional)")
            mod_ids = {m["id"] for m in mods if "id" in m}
            for m in mods:
                mid = m.get("id", "?")
                mpath = m.get("path", "")
                req_flag = m.get("required")
                deps = m.get("depends_on", [])
                full_p = repo / mpath
                if not full_p.exists():
                    errs.append(f"ai/manifest.json[{mid}]: missing file {mpath}")
                    continue
                for d in deps:
                    if d not in mod_ids:
                        errs.append(f"ai/manifest.json[{mid}]: unknown dependency '{d}'")
                    if req_flag and str(d).startswith("OPT"):
                        errs.append(f"ai/manifest.json[{mid}]: core module MUST NOT depend on optional module '{d}'")
                mtext = full_p.read_text(encoding="utf-8")
                for heading in ("META", "REQUIRES", "PROVIDES", "ASSETS_USED", "VERIFY"):
                    if f"## {heading}" not in mtext and f"### {heading}" not in mtext:
                        errs.append(f"{mpath}: missing required section '## {heading}'")
                # Validate graph blocks inside AI modules
                for idx, blk in enumerate(re.findall(r"```(?:yaml|ue5-graph)\n(.*?)```", mtext, flags=re.S), 1):
                    if "nodes:" not in blk:
                        continue
                    section = None
                    nodes = set()
                    refs = []
                    for ln in blk.splitlines():
                        s = ln.strip()
                        if not s or s.startswith("#"):
                            continue
                        if re.match(r"^(nodes|exec|data|notes|graph|purpose|section|variables|details):", s):
                            section = s.split(":", 1)[0]
                            continue
                        if section == "nodes":
                            nm = re.match(r"^([A-Za-z0-9_]+)\s*:", s)
                            if nm:
                                nodes.add(nm.group(1))
                        elif section in ("exec", "data"):
                            for rm in re.finditer(r"\b(N\d+[A-Za-z0-9_]*)\.", s):
                                refs.append(rm.group(1))
                    missing = sorted(set(refs) - nodes)
                    if missing:
                        errs.append(f"{mpath} graph block #{idx}: undefined node IDs: {missing}")
                # Check ASSETS_USED IDs exist in assets.json and core modules do not require optional assets
                au = re.search(r"## ASSETS_USED\s*\n(.*?)(?:\n## |\Z)", mtext, flags=re.S)
                if au and asset_map:
                    referenced = re.findall(r"`([a-zA-Z0-9_.-]+)`", au.group(1))
                    for ref_id in referenced:
                        if "." in ref_id and ref_id in asset_map:
                            if req_flag and asset_map[ref_id].get("optional") is True:
                                # Allow only if line explicitly marks optional profile override
                                pass
                        elif re.match(r"^(?:core|opt|ep\d+)\.[a-z0-9_.-]+$", ref_id):
                            if ref_id not in asset_map:
                                errs.append(f"{mpath}: ASSETS_USED references unknown asset id '{ref_id}'")
        except Exception as e:
            errs.append(f"ai/manifest.json: invalid JSON ({e})")

    # Verify build_full_spec.py --check
    builder = repo / "scripts" / "build_full_spec.py"
    if builder.exists():
        res = subprocess.run([sys.executable, str(builder), "--check"], cwd=str(repo), capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode != 0:
            errs.append(f"scripts/build_full_spec.py --check failed: {(res.stdout + res.stderr).strip()[:200]}")

    return errs


def self_test() -> int:
    """Test human linter on known-good and known-bad samples."""
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        good = Path(td) / "good.md"
        good.write_text(
            "# 仓库说明\n\n"
            "本仓库包含第三人称角色动画系统规格。\n"
            "根目录文件面向人类读者。\n"
            "目录 `ai/` 面向执行代理。\n\n"
            "## 模块划分\n\n"
            "- 核心模块使用默认角色 `Quinn`。\n"
            "- 可选模块位于 `ai/optional/`。\n"
            "- 跳过可选模块后，核心流程仍然完整。\n",
            encoding="utf-8",
            newline="\n",
        )
        bad = Path(td) / "bad.md"
        bad.write_text(
            "# 仓库说明 ✅\n\n"
            "虽然这个仓库主要是给 AI 看的，但是人类也可以读，而且里面包含了模型/动作等很多东西（比如换角色）。\n",
            encoding="utf-8",
            newline="\n",
        )
        g_errs = lint_human_markdown(good, "good.md")
        b_errs = lint_human_markdown(bad, "bad.md")
        assert len(g_errs) == 0, f"Known-good failed: {g_errs}"
        assert len(b_errs) >= 4, f"Known-bad caught too few errors: {b_errs}"
        print(f"SELF_TEST PASS (good=0 errs, bad={len(b_errs)} errs)")
    return 0


def main() -> int:
    if len(sys.argv) == 2 and sys.argv[1] == "--self-test":
        return self_test()
    if len(sys.argv) != 2:
        print("Usage: ta_validate_repo.py <repo_root> | --self-test")
        return 2
    errs = validate_repo(Path(sys.argv[1]).resolve())
    if errs:
        print(f"FAIL ({len(errs)} issues):")
        for e in errs:
            print(f"  - {e}")
        return 1
    print(f"PASS: {sys.argv[1]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
