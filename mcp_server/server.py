"""Knowledge Base MCP Server — search_kb, get_entity, list_recent, kb_status.

Two data sources:
  * local  (default): read wiki/ from a local checkout of the repo.
  * github (KB_SOURCE=github, or auto when no local wiki/ is found):
    download the repo tarball from GitHub, extract only wiki/ into a
    local cache, and query that. No full clone needed.

Environment variables:
  KNOWLEDGE_BASE_PATH  Local repo root. Default: two levels above this file.
  KB_SOURCE            "local" | "github" | "auto" (default "auto").
  KB_AUTO_PULL         "1" to `git pull --ff-only` at startup (local only).
  KB_GITHUB_REPO       owner/name for remote mode (default mufans/knowledge-base).
  KB_GITHUB_REF        Branch/tag for remote mode (default main).
  KB_CACHE_DIR         Remote cache dir (default ~/.cache/knowledge-base-mcp).
  KB_CACHE_TTL_HOURS   Remote cache freshness window (default 6).
  GITHUB_TOKEN         Optional read-only token for private repos.
"""

import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import time
import urllib.request
from datetime import date, datetime, timedelta
from pathlib import Path

try:
    from mcp.server.fastmcp import FastMCP
except ImportError:  # allow importing core logic for tests without mcp installed
    class FastMCP:  # type: ignore[no-redef]
        def __init__(self, *args, **kwargs):
            pass

        def tool(self):
            return lambda fn: fn

        def run(self, *args, **kwargs):
            raise SystemExit("mcp package is not installed; run via `uv run python server.py`")


CATEGORIES = ["concepts", "entities", "sources", "syntheses"]

# ---------------------------------------------------------------------------
# Source resolution (local checkout vs GitHub tarball cache)
# ---------------------------------------------------------------------------

KB_PATH = Path(
    os.environ.get("KNOWLEDGE_BASE_PATH")
    or Path(__file__).resolve().parent.parent
).expanduser()

KB_SOURCE = os.environ.get("KB_SOURCE", "auto").lower()
KB_GITHUB_REPO = os.environ.get("KB_GITHUB_REPO", "mufans/knowledge-base")
KB_GITHUB_REF = os.environ.get("KB_GITHUB_REF", "main")
KB_CACHE_DIR = Path(
    os.environ.get("KB_CACHE_DIR", "~/.cache/knowledge-base-mcp")
).expanduser()
KB_CACHE_TTL_HOURS = float(os.environ.get("KB_CACHE_TTL_HOURS", "6"))

_source_info: dict = {"source": "local", "cache_updated_at": None, "note": None}


def _cache_wiki_dir() -> Path:
    return KB_CACHE_DIR / "wiki"


def _cache_meta_path() -> Path:
    return KB_CACHE_DIR / "cache-meta.json"


def _read_cache_meta() -> dict:
    try:
        return json.loads(_cache_meta_path().read_text(encoding="utf-8"))
    except Exception:
        return {}


def _cache_is_fresh() -> bool:
    meta = _read_cache_meta()
    ts = meta.get("fetched_at_epoch")
    if not ts or not _cache_wiki_dir().is_dir():
        return False
    if meta.get("repo") != KB_GITHUB_REPO or meta.get("ref") != KB_GITHUB_REF:
        return False
    return (time.time() - float(ts)) < KB_CACHE_TTL_HOURS * 3600


def _extract_wiki_from_tarball(data: bytes, dest_wiki: Path) -> int:
    """Extract only */wiki/** from a GitHub tarball into dest_wiki.

    Returns number of markdown files extracted. Pure function over bytes so
    it can be unit-tested with a synthetic tar.gz.
    """
    count = 0
    tmp = dest_wiki.parent / (dest_wiki.name + ".tmp")
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir(parents=True, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tf:
        for member in tf.getmembers():
            parts = Path(member.name).parts
            # GitHub tarballs: <repo>-<ref>/wiki/<category>/<page>.md
            if len(parts) < 3 or parts[1] != "wiki" or not member.isfile():
                continue
            rel = Path(*parts[2:])
            if rel.suffix != ".md":
                continue
            target = (tmp / rel).resolve()
            if not str(target).startswith(str(tmp.resolve())):
                continue  # path traversal guard
            target.parent.mkdir(parents=True, exist_ok=True)
            src = tf.extractfile(member)
            if src is None:
                continue
            target.write_bytes(src.read())
            count += 1
    if dest_wiki.exists():
        shutil.rmtree(dest_wiki)
    tmp.rename(dest_wiki)
    return count


def _download_tarball() -> bytes:
    url = f"https://codeload.github.com/{KB_GITHUB_REPO}/tar.gz/refs/heads/{KB_GITHUB_REF}"
    req = urllib.request.Request(url, headers={"User-Agent": "knowledge-base-mcp"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def _ensure_remote_cache(force: bool = False) -> Path:
    """Make sure the wiki cache exists and is fresh; fall back to stale cache."""
    wiki = _cache_wiki_dir()
    if not force and _cache_is_fresh():
        meta = _read_cache_meta()
        _source_info.update(
            source="github-cache",
            cache_updated_at=meta.get("fetched_at"),
            note="cache within TTL",
        )
        return wiki
    try:
        data = _download_tarball()
        count = _extract_wiki_from_tarball(data, wiki)
        KB_CACHE_DIR.mkdir(parents=True, exist_ok=True)
        now = datetime.now().astimezone()
        meta = {
            "repo": KB_GITHUB_REPO,
            "ref": KB_GITHUB_REF,
            "fetched_at": now.isoformat(timespec="seconds"),
            "fetched_at_epoch": time.time(),
            "pages": count,
        }
        _cache_meta_path().write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
        _source_info.update(source="github", cache_updated_at=meta["fetched_at"], note=None)
    except Exception as exc:  # network down etc. — serve stale cache if present
        print(f"[knowledge-base-mcp] remote fetch failed: {exc}", file=sys.stderr)
        meta = _read_cache_meta()
        _source_info.update(
            source="github-cache-stale" if wiki.is_dir() else "github-unavailable",
            cache_updated_at=meta.get("fetched_at"),
            note=f"fetch failed, using existing cache: {exc}" if wiki.is_dir() else str(exc),
        )
    return wiki


def _resolve_wiki_dir() -> Path:
    local_wiki = KB_PATH / "wiki"
    if KB_SOURCE == "github":
        return _ensure_remote_cache()
    if KB_SOURCE == "local":
        _source_info.update(source="local", cache_updated_at=None, note=None)
        return local_wiki
    # auto: prefer a real local checkout, otherwise remote cache
    if local_wiki.is_dir() and any(local_wiki.rglob("*.md")):
        _source_info.update(source="local", cache_updated_at=None, note=None)
        return local_wiki
    return _ensure_remote_cache()


def _maybe_auto_pull() -> None:
    if os.environ.get("KB_AUTO_PULL") != "1":
        return
    if _source_info.get("source") != "local":
        return
    try:
        subprocess.run(
            ["git", "-C", str(KB_PATH), "pull", "--ff-only"],
            capture_output=True, text=True, timeout=60,
        )
    except Exception as exc:
        print(f"[knowledge-base-mcp] git pull failed (continuing): {exc}", file=sys.stderr)


WIKI_DIR = _resolve_wiki_dir()
_maybe_auto_pull()

mcp = FastMCP("knowledge-base")


# ---------------------------------------------------------------------------
# Page parsing helpers
# ---------------------------------------------------------------------------

def _find_md_files(category: str | None = None) -> list[Path]:
    cats = [category] if category else CATEGORIES
    files: list[Path] = []
    for cat in cats:
        d = WIKI_DIR / cat
        if not d.is_dir():
            continue
        for f in sorted(d.rglob("*.md")):
            if f.stem != "index":
                files.append(f)
    return files


def _parse_yaml_frontmatter(text: str) -> tuple[dict, str]:
    """Minimal YAML frontmatter parser (scalars + simple lists)."""
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end == -1:
        return {}, text
    block, body = text[3:end], text[end + 4:]
    meta: dict = {}
    current_key = None
    for line in block.splitlines():
        if re.match(r"^\s*-\s+", line) and current_key:
            meta.setdefault(current_key, [])
            if isinstance(meta[current_key], list):
                meta[current_key].append(line.strip()[2:].strip().strip("\"'"))
            continue
        m = re.match(r"^([\w-]+):\s*(.*)$", line)
        if not m:
            continue
        key, value = m.group(1), m.group(2).strip()
        current_key = key
        if value.startswith("[") and value.endswith("]"):
            meta[key] = [v.strip().strip("\"'") for v in value[1:-1].split(",") if v.strip()]
        elif value:
            meta[key] = value.strip("\"'")
        else:
            meta[key] = []
    return meta, body.lstrip("\n")


def _parse_meta(text: str, fpath: Path) -> tuple[dict, str]:
    """Merge YAML frontmatter with the legacy blockquote header format."""
    meta, body = _parse_yaml_frontmatter(text)

    tags = meta.get("tags") or []
    if isinstance(tags, str):
        tags = [t.strip() for t in re.split(r"[,\s]+", tags) if t.strip()]
    if not tags:
        m = re.search(r">\s*tags:\s*(.+)", text)
        if m:
            tags = re.findall(r"#(\S+)", m.group(1))
    meta["tags"] = [t.lstrip("#") for t in tags]

    if "source_url" not in meta:
        m = re.search(r">\s*source:\s*\[(.+?)\]\((.+?)\)", text)
        if m:
            meta.setdefault("source", m.group(1))
            meta["source_url"] = m.group(2)

    score = meta.get("score") or meta.get("rating")
    if score is None:
        m = re.search(r"综合\s+([\d.]+)/10", text)
        score = float(m.group(1)) if m else None
    try:
        meta["score"] = float(score) if score is not None else None
    except (TypeError, ValueError):
        meta["score"] = None

    if not meta.get("title"):
        h1 = re.search(r"^#\s+(.+)$", body, re.MULTILINE)
        meta["title"] = h1.group(1).strip() if h1 else fpath.stem

    meta["updated"] = _page_date(meta, fpath)
    return meta, body


def _page_date(meta: dict, fpath: Path) -> str:
    for key in ("updated", "date", "modified", "created", "published"):
        value = str(meta.get(key) or "")
        m = re.search(r"\d{4}-\d{2}-\d{2}", value)
        if m:
            return m.group(0)
    m = re.match(r"(\d{4}-\d{2}-\d{2})", fpath.stem)
    if m:
        return m.group(1)
    try:
        return datetime.fromtimestamp(fpath.stat().st_mtime).strftime("%Y-%m-%d")
    except OSError:
        return ""


def _load_page(fpath: Path) -> dict:
    text = fpath.read_text(encoding="utf-8", errors="ignore")
    meta, body = _parse_meta(text, fpath)
    try:
        rel = fpath.relative_to(WIKI_DIR)
        category = rel.parts[0] if rel.parts else ""
        rel_str = str(rel)
    except ValueError:
        category, rel_str = "", fpath.name
    return {
        "title": meta["title"],
        "path": rel_str,
        "category": category,
        "score": meta.get("score"),
        "tags": meta.get("tags", []),
        "summary": str(meta.get("description") or _get_summary(body)),
        "updated": meta.get("updated", ""),
        "meta": meta,
        "body": body,
        "file": fpath,
    }


def _get_summary(text: str) -> str:
    paragraph: list[str] = []
    for line in text.split("\n"):
        stripped = line.strip()
        if stripped.startswith(">") or stripped.startswith("#") or stripped == "---":
            continue
        if stripped:
            paragraph.append(stripped)
        elif paragraph:
            break
    return " ".join(paragraph)[:200]


def _parse_sections(text: str, max_chars: int = 500) -> list[dict]:
    sections = []
    current_heading, current_lines, started = "概述", [], False
    for line in text.split("\n"):
        if re.match(r"^# ", line) and not started:
            started = True
            continue
        hm = re.match(r"^## (.+)", line)
        if hm:
            content = "\n".join(current_lines).strip()
            if content:
                sections.append({"heading": current_heading, "content": content[:max_chars]})
            current_heading, current_lines = hm.group(1).strip(), []
        else:
            current_lines.append(line)
    content = "\n".join(current_lines).strip()
    if content:
        sections.append({"heading": current_heading, "content": content[:max_chars]})
    return sections


# ---------------------------------------------------------------------------
# Search
# ---------------------------------------------------------------------------

def _query_terms(query: str) -> tuple[list[str], str]:
    """Split a query into terms; 'a OR b' / 'a | b' means OR, else AND."""
    if re.search(r"\s+OR\s+|\|", query):
        terms = [t.strip() for t in re.split(r"\s+OR\s+|\|", query) if t.strip()]
        return terms, "or"
    return [t for t in query.split() if t], "and"


def _rg_candidates(terms: list[str], category: str | None) -> set[Path] | None:
    """Use ripgrep to narrow candidates when available; None = scan all."""
    if shutil.which("rg") is None:
        return None
    cats = [category] if category else CATEGORIES
    dirs = [str(WIKI_DIR / c) for c in cats if (WIKI_DIR / c).is_dir()]
    if not dirs:
        return set()
    cmd = ["rg", "--no-heading", "-l", "-i", "--glob", "!index.md"]
    for term in terms:
        cmd += ["-e", re.escape(term)]
    cmd += dirs
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return None
    return {Path(p) for p in result.stdout.strip().split("\n") if p}


def _highlights(body: str, terms: list[str], max_lines: int = 3) -> list[str]:
    out = []
    for line in body.split("\n"):
        stripped = line.strip()
        if not stripped or stripped.startswith(">") or stripped.startswith("#"):
            continue
        if any(t.lower() in stripped.lower() for t in terms):
            out.append(stripped[:200])
            if len(out) >= max_lines:
                break
    return out


@mcp.tool()
def search_kb(
    query: str,
    category: str | None = None,
    tag: str | None = None,
    limit: int = 10,
    match: str = "and",
) -> list[dict]:
    """Full-text search the knowledge base wiki (Chinese/English friendly).

    Args:
        query: Keywords. Space-separated terms are AND-matched;
            use "a OR b" or "a | b" for OR matching.
        category: Optional filter — concepts, entities, sources, syntheses.
        tag: Optional tag filter (exact, case-insensitive).
        limit: Max results (default 10).
        match: "and" (default) or "or" for multi-term queries.
    """
    terms, parsed_mode = _query_terms(query)
    mode = match.lower() if match else parsed_mode
    if parsed_mode == "or":
        mode = "or"
    if not terms:
        return []

    candidates = _rg_candidates(terms, category)
    files = _find_md_files(category)
    if candidates is not None:
        files = [f for f in files if f in candidates]

    results = []
    for fpath in files:
        page = _load_page(fpath)
        if tag and tag.lower() not in [t.lower() for t in page["tags"]]:
            continue
        haystack = f"{page['title']}\n{' '.join(page['tags'])}\n{page['body']}".lower()
        hits = [t for t in terms if t.lower() in haystack]
        if mode == "and" and len(hits) < len(terms):
            continue
        if mode == "or" and not hits:
            continue
        # Rank: title/tag hits weigh more than body hits.
        rank = sum(
            3 if t.lower() in page["title"].lower()
            else 2 if t.lower() in " ".join(page["tags"]).lower()
            else 1
            for t in hits
        )
        results.append((rank, page))

    results.sort(key=lambda x: (x[0], x[1]["updated"]), reverse=True)
    return [
        {
            "title": p["title"],
            "path": p["path"],
            "category": p["category"],
            "score": p["score"],
            "tags": p["tags"],
            "summary": p["summary"],
            "key_concepts": p["tags"][:5],
            "highlights": _highlights(p["body"], terms),
            "updated": p["updated"],
        }
        for _, p in results[:limit]
    ]


@mcp.tool()
def get_entity(name: str) -> dict | None:
    """Get one wiki page by path, filename, or (fuzzy) title.

    Args:
        name: e.g. "OpenClaw", "entities/OpenClaw.md", or part of a title.
    """
    files = _find_md_files()
    target = None
    needle = name.strip().lower().removesuffix(".md")
    for fpath in files:  # exact path / stem first
        rel = str(fpath.relative_to(WIKI_DIR)).lower().removesuffix(".md")
        if needle in (rel, fpath.stem.lower()):
            target = fpath
            break
    if target is None:  # fuzzy title / stem match
        for fpath in files:
            page = _load_page(fpath)
            if needle in page["title"].lower() or needle in fpath.stem.lower():
                target = fpath
                break
    if target is None:
        return None

    page = _load_page(target)
    pages = [_load_page(f) for f in files]
    my_tags = {t.lower() for t in page["tags"]}
    related = [
        {"name": p["title"], "path": p["path"], "shared_tags": sorted(my_tags & {t.lower() for t in p["tags"]})}
        for p in pages
        if p["path"] != page["path"] and my_tags & {t.lower() for t in p["tags"]}
    ]
    related.sort(key=lambda r: len(r["shared_tags"]), reverse=True)
    # Legacy in-page markdown links are kept as additional related entries.
    seen = {r["path"] for r in related}
    for m in re.finditer(r"\[([^\]]+)\]\(([^)]+\.md)\)", page["body"]):
        link_name, link_path = m.group(1), m.group(2)
        if link_path.startswith("http"):
            continue
        resolved = (target.parent / link_path).resolve()
        try:
            rel = str(resolved.relative_to(WIKI_DIR.resolve()))
        except ValueError:
            continue
        if rel not in seen and resolved.stem != "index":
            related.append({"name": link_name, "path": rel, "shared_tags": []})
            seen.add(rel)

    meta = {k: v for k, v in page["meta"].items() if k not in ("title",)}
    return {
        "title": page["title"],
        "path": page["path"],
        "category": page["category"],
        "score": page["score"],
        "tags": page["tags"],
        "source_url": page["meta"].get("source_url"),
        "updated": page["updated"],
        "metadata": meta,
        "content": page["body"][:20000],
        "sections": _parse_sections(page["body"]),
        "related": related[:10],
    }


@mcp.tool()
def list_recent(
    category: str | None = None,
    days: int = 7,
    min_score: float = 7.0,
    limit: int = 20,
) -> list[dict]:
    """List recently updated wiki pages.

    Args:
        category: Optional filter — concepts, entities, sources, syntheses.
        days: How many days back to look (default 7).
        min_score: Minimum composite score (default 7.0; use 0 for all).
        limit: Max results (default 20).
    """
    cutoff = (date.today() - timedelta(days=days)).isoformat()
    results = []
    for fpath in _find_md_files(category):
        page = _load_page(fpath)
        if page["updated"] < cutoff:
            continue
        if (page["score"] or 0) < min_score:
            continue
        results.append({
            "title": page["title"],
            "path": page["path"],
            "category": page["category"],
            "score": page["score"],
            "tags": page["tags"],
            "summary": page["summary"],
            "updated": page["updated"],
        })
    results.sort(key=lambda x: x["updated"], reverse=True)
    return results[:limit]


@mcp.tool()
def kb_status(refresh: bool = False) -> dict:
    """Knowledge base freshness: page counts, newest page, stale pages, source.

    Args:
        refresh: In remote (github) mode, force re-download ignoring cache TTL.
    """
    global WIKI_DIR
    if refresh and _source_info.get("source", "").startswith("github"):
        WIKI_DIR = _ensure_remote_cache(force=True)

    counts: dict[str, int] = {}
    newest = ""
    stale = 0
    stale_cutoff = (date.today() - timedelta(days=180)).isoformat()
    total = 0
    for fpath in _find_md_files():
        page = _load_page(fpath)
        counts[page["category"]] = counts.get(page["category"], 0) + 1
        total += 1
        newest = max(newest, page["updated"])
        if page["updated"] and page["updated"] < stale_cutoff:
            stale += 1
    return {
        "total_pages": total,
        "counts_by_category": counts,
        "newest_page_date": newest or None,
        "stale_pages_over_180d": stale,
        "source": _source_info.get("source"),
        "cache_updated_at": _source_info.get("cache_updated_at"),
        "note": _source_info.get("note"),
        "repo": KB_GITHUB_REPO if str(_source_info.get("source", "")).startswith("github") else None,
        "wiki_dir": str(WIKI_DIR),
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")
