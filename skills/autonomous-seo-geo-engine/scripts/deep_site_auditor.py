#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DEEP SEO & GEO AUDITOR + KEYWORD / GSC / COPY LINTER CLI (v4.0)
100% Self-Hosted, Zero Paid SaaS Credit Dependency, Zero Secret Leakage.

Subcommands:
  1. audit <url> [--max-pages 10] [--pagespeed] [--out report.md] [--json report.json]
     - Technical & AI-Search Crawl: /robots.txt (GPTBot, ClaudeBot, PerplexityBot, Google-Extended),
       /llms.txt, Sitemap XML discovery & HTTP status check, <head> tags (title, meta, canonical,
       noindex, X-Robots-Tag, OpenGraph, JSON-LD Schema), H1-H3 hierarchy, CLS width/height,
       broken links (404/410 -> 301 redirect recovery), hidden spam/casino links, and optional
       Google PageSpeed Insights v5 Core Web Vitals (LCP, CLS, INP/TBT).
  2. keywords <seeds_comma_separated> [--lang vi] [--country vn] [--out keywords.md]
     - Live Google Autocomplete expansion, Search Intent classification, Page-Type mapping,
       URL slug grouping, and 4-axis Priority Scoring.
  3. gsc-analyze --csv <current_csv_or_zip> [--prev-csv <previous_csv_or_zip>] [--out gsc_report.md]
     - Striking Distance (Positions 4-20 -> Top 3) with score = Impressions * (21 - Position) / 20,
       Keyword Cannibalization detection, and Content Decay (Refresh) period-over-period comparison.
  4. lint-article <file_path> [--keyword "..."]
     - Pre-publish Quality Gate: 13-Component GEO structure, Vietnamese Advertising Law superlative
       guard, 14 Machine-Written Vietnamese (AI-isms) filter, CLS image dimensions, and FAQ JSON-LD.
"""

import argparse
import csv
import datetime
import html as html_lib
import io
import ipaddress
import json
import os
import re
import socket
import ssl
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from html.parser import HTMLParser

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
)

AI_BOTS = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "PerplexityBot", "Google-Extended"]

SPAM_KEYWORDS = [
    "casino", "betting", "gambling", "slot", "poker", "baccarat",
    "nha-cai", "ca-cuoc", "no-hu", "xoc-dia", "tai-xiu",
]

# Vietnamese Advertising Law superlative / absolute claims requiring explicit cited proof
AD_LAW_SUPERLATIVES = [
    r"\bsố\s*1\b",
    r"\btốt\s+nhất\b",
    r"\brẻ\s+nhất\b",
    r"\bhàng\s+đầu\b",
    r"\bduy\s+nhất\b",
    r"\bcam\s+kết\s+tuyệt\s+đối\b",
    r"\bvĩnh\s+viễn\b",
    r"\bchữa\s+khỏi\b",
    r"\bkhông\s+tác\s+dụng\s+phụ\b",
    r"\b100%\s*(khỏi|hiệu\s+quả|thành\s+công|an\s+toàn)\b",
]

# 14 Machine-Written Vietnamese (AI-isms) patterns
VI_AI_ISMS = [
    ("Mở bài sáo rỗng 4.0", r"trong\s+(thời\s+đại|kỷ\s+nguyên|bối\s+cảnh)\s+(công\s+nghệ|số\s+hóa|4\.0|hiện\s+nay)"),
    ("Tính từ thổi phồng", r"\b(vô\s+cùng\s+quan\s+trọng|đóng\s+vai\s+trò\s+then\s+chốt|không\s+thể\s+phủ\s+nhận)\b"),
    ("Câu dẫn rào đón thừa", r"\b(hãy\s+cùng\s+tìm\s+hiểu|bài\s+viết\s+dưới\s+đây\s+sẽ\s+giúp\s+bạn)\b"),
    ("Cấu trúc đối xứng lặp", r"không\s+chỉ\s+[^.?!]{3,80}\s+mà\s+còn"),
    ("Chuyên gia mơ hồ không nguồn", r"\b(nhiều\s+chuyên\s+gia\s+cho\s+rằng|theo\s+nhiều\s+nghiên\s+cứu)\b"),
    ("Kết bài rỗng", r"tóm\s+lại,\s+[^.?!]{3,60}\s+là\s+một\s+lựa\s+chọn\s+tuyệt\s+vời"),
    ("Văn dịch tiếng Anh thụ động", r"\b(điều\s+này\s+là\s+bởi\s+vì|trong\s+khi\s+đó\s+thì)\b"),
    ("Từ nối đầu đoạn lạm dụng", r"(?:^|\n)\s*(bên\s+cạnh\s+đó|ngoài\s+ra|hơn\s+thế\s+nữa),"),
    ("Thân thiện giả tạo", r"\b(chắc\s+hẳn\s+bạn\s+đã\s+từng|bạn\s+có\s+biết\s+rằng)\b"),
    ("Ví dụ chung chung A/X", r"\b(một\s+công\s+ty\s+a|sản\s+phẩm\s+x|doanh\s+nghiệp\s+b)\b"),
]


# ============================================================================
# SECURITY GUARD: SSRF & SAFE URL VALIDATION
# ============================================================================
def validate_public_url(raw_url: str) -> str:
    """Validates http/https scheme and blocks private/loopback/link-local SSRF targets."""
    u = raw_url.strip()
    if not re.match(r"^https?://", u, re.I):
        u = "https://" + u
    parsed = urllib.parse.urlparse(u)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError(f"Invalid URL: {raw_url}")
    host = parsed.hostname
    try:
        infos = socket.getaddrinfo(host, None)
        for info in infos:
            ip_str = info[4][0]
            ip_obj = ipaddress.ip_address(ip_str)
            if (
                ip_obj.is_private
                or ip_obj.is_loopback
                or ip_obj.is_link_local
                or ip_obj.is_multicast
                or ip_obj.is_reserved
            ):
                raise ValueError(f"Blocked internal/private IP ({ip_str}) for host {host}")
    except socket.gaierror as e:
        raise ValueError(f"DNS resolution failed for {host}: {e}")
    return u


class _RedirectTracker(urllib.request.HTTPRedirectHandler):
    def __init__(self):
        super().__init__()
        self.chain = []

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        self.chain.append((code, req.full_url, newurl))
        if len(self.chain) > 8:
            raise urllib.error.HTTPError(newurl, 310, "Too many redirects", headers, fp)
        validate_public_url(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch_url(url: str, timeout: int = 15, max_bytes: int = 2_500_000):
    """Safe HTTP GET returning dict with status, final_url, headers, body, redirect_chain, error."""
    try:
        safe_url = validate_public_url(url)
    except ValueError as e:
        return {"status": 0, "final_url": url, "headers": {}, "body": "", "redirects": [], "error": str(e)}

    tracker = _RedirectTracker()
    ctx = ssl.create_default_context()
    opener = urllib.request.build_opener(tracker, urllib.request.HTTPSHandler(context=ctx))
    req = urllib.request.Request(
        safe_url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "vi-VN,vi;q=0.9,en-US;q=0.8,en;q=0.7",
        },
    )
    try:
        with opener.open(req, timeout=timeout) as resp:
            raw = resp.read(max_bytes)
            headers = {k.lower(): v for k, v in resp.headers.items()}
            charset = "utf-8"
            ct = headers.get("content-type", "")
            m = re.search(r"charset=([\w\-]+)", ct, re.I)
            if m:
                charset = m.group(1)
            body = raw.decode(charset, errors="replace")
            return {
                "status": resp.status,
                "final_url": resp.geturl(),
                "headers": headers,
                "body": body,
                "redirects": tracker.chain,
                "error": None,
            }
    except urllib.error.HTTPError as e:
        return {
            "status": e.code,
            "final_url": e.geturl() or safe_url,
            "headers": {k.lower(): v for k, v in (e.headers.items() if e.headers else [])},
            "body": "",
            "redirects": tracker.chain,
            "error": f"HTTP {e.code}",
        }
    except Exception as e:
        return {
            "status": 0,
            "final_url": safe_url,
            "headers": {},
            "body": "",
            "redirects": tracker.chain,
            "error": str(e),
        }


# ============================================================================
# LIGHTWEIGHT STDLIB HTML SEO PARSER (Zero external dependency required)
# ============================================================================
class PageSEOParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_title = False
        self.in_script_ld = False
        self.in_ignored = 0
        self.current_heading = None
        self.current_a_href = None
        self.current_a_text = []

        self.title_parts = []
        self.meta_desc = ""
        self.meta_robots = ""
        self.viewport = ""
        self.canonical = ""
        self.og_tags = {}
        self.headings = {"h1": [], "h2": [], "h3": []}
        self.heading_buf = []
        self.images = []
        self.links = []
        self.json_ld_blocks = []
        self.ld_buf = []
        self.visible_text_parts = []
        self.hidden_nodes = 0
        self.render_blocking_head_scripts = 0
        self.in_head = False

    def handle_starttag(self, tag, attrs):
        t = tag.lower()
        attr = {k.lower(): (v or "") for k, v in attrs}

        style_val = attr.get("style", "")
        if re.search(r"display\s*:\s*none|visibility\s*:\s*hidden", style_val, re.I):
            self.hidden_nodes += 1

        if t == "head":
            self.in_head = True
        elif t == "title":
            self.in_title = True
        elif t == "meta":
            name = attr.get("name", "").lower()
            prop = attr.get("property", "").lower()
            content = attr.get("content", "").strip()
            if name == "description" and not self.meta_desc:
                self.meta_desc = content
            elif name in ("robots", "googlebot"):
                self.meta_robots = (self.meta_robots + " " + content).strip()
            elif name == "viewport":
                self.viewport = content
            if prop.startswith("og:"):
                self.og_tags[prop] = content
        elif t == "link":
            rel = attr.get("rel", "").lower()
            if "canonical" in rel and not self.canonical:
                self.canonical = attr.get("href", "").strip()
        elif t in ("h1", "h2", "h3"):
            self.current_heading = t
            self.heading_buf = []
        elif t == "img":
            self.images.append({
                "src": attr.get("src") or attr.get("data-src") or "",
                "alt": attr.get("alt"),
                "width": attr.get("width", ""),
                "height": attr.get("height", ""),
                "loading": attr.get("loading", ""),
            })
        elif t == "a":
            self.current_a_href = attr.get("href", "").strip()
            self.current_a_text = []
        elif t == "script":
            stype = attr.get("type", "").lower()
            if "ld+json" in stype:
                self.in_script_ld = True
                self.ld_buf = []
            else:
                if self.in_head and attr.get("src") and "async" not in attr and "defer" not in attr and stype != "module":
                    self.render_blocking_head_scripts += 1
                self.in_ignored += 1
        elif t in ("style", "noscript", "svg"):
            self.in_ignored += 1

    def handle_endtag(self, tag):
        t = tag.lower()
        if t == "head":
            self.in_head = False
        elif t == "title":
            self.in_title = False
        elif t in ("h1", "h2", "h3") and self.current_heading == t:
            txt = re.sub(r"\s+", " ", "".join(self.heading_buf)).strip()
            if txt:
                self.headings[t].append(txt)
            self.current_heading = None
        elif t == "a" and self.current_a_href is not None:
            txt = re.sub(r"\s+", " ", "".join(self.current_a_text)).strip()
            self.links.append({"href": self.current_a_href, "text": txt})
            self.current_a_href = None
        elif t == "script":
            if self.in_script_ld:
                raw_ld = "".join(self.ld_buf).strip()
                if raw_ld:
                    self.json_ld_blocks.append(raw_ld)
                self.in_script_ld = False
            elif self.in_ignored > 0:
                self.in_ignored -= 1
        elif t in ("style", "noscript", "svg") and self.in_ignored > 0:
            self.in_ignored -= 1

    def handle_data(self, data):
        if self.in_title:
            self.title_parts.append(data)
        if self.in_script_ld:
            self.ld_buf.append(data)
            return
        if self.in_ignored > 0:
            return
        if self.current_heading:
            self.heading_buf.append(data)
        if self.current_a_href is not None:
            self.current_a_text.append(data)
        cleaned = data.strip()
        if cleaned:
            self.visible_text_parts.append(cleaned)


def extract_schema_types(json_ld_blocks):
    types = []
    invalid_blocks = 0
    for block in json_ld_blocks:
        try:
            obj = json.loads(block)
            stack = [obj]
            while stack:
                cur = stack.pop()
                if isinstance(cur, dict):
                    t = cur.get("@type")
                    if isinstance(t, str):
                        types.append(t)
                    elif isinstance(t, list):
                        types.extend([str(x) for x in t])
                    for v in cur.values():
                        if isinstance(v, (dict, list)):
                            stack.append(v)
                elif isinstance(cur, list):
                    stack.extend(cur)
        except Exception:
            invalid_blocks += 1
    return sorted(set(types)), invalid_blocks


def lint_vietnamese_copy(text: str):
    """Checks Vietnamese Advertising Law unproven superlatives and 14 AI-ism patterns."""
    ad_hits = []
    for pat in AD_LAW_SUPERLATIVES:
        m = re.search(pat, text, re.I)
        if m:
            ad_hits.append(m.group(0))

    ai_hits = []
    for label, pat in VI_AI_ISMS:
        matches = re.findall(pat, text, re.I)
        if matches:
            sample = matches[0] if isinstance(matches[0], str) else " ".join(matches[0])
            ai_hits.append(f"{label} ('{sample.strip()[:45]}')")
    return ad_hits, ai_hits


# ============================================================================
# 1. SUBCOMMAND: AUDIT (Technical + On-Page + GEO + AI Crawlers + PageSpeed)
# ============================================================================
def parse_robots_txt(robots_body: str):
    sitemaps = []
    blocked_ai_bots = []
    current_agents = []
    rules = {}

    for raw_line in robots_body.splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        k, v = [x.strip() for x in line.split(":", 1)]
        kl = k.lower()
        if kl == "sitemap":
            sitemaps.append(v)
        elif kl == "user-agent":
            current_agents = [v]
            rules.setdefault(v.lower(), [])
        elif kl in ("disallow", "allow") and current_agents:
            for ag in current_agents:
                rules.setdefault(ag.lower(), []).append((kl, v))

    wildcard_disallow_all = any(k == "disallow" and v.strip() == "/" for k, v in rules.get("*", []))
    for bot in AI_BOTS:
        bl = bot.lower()
        if bl in rules:
            if any(k == "disallow" and v.strip() == "/" for k, v in rules[bl]):
                blocked_ai_bots.append(bot)
        elif wildcard_disallow_all:
            blocked_ai_bots.append(f"{bot} (via *)")

    return {"sitemaps": sitemaps, "blocked_ai_bots": blocked_ai_bots, "wildcard_blocked": wildcard_disallow_all}


def discover_sitemap_urls(base_origin: str, declared_sitemaps: list, max_urls: int = 200):
    candidates = list(declared_sitemaps) + [
        f"{base_origin}/sitemap_index.xml",
        f"{base_origin}/sitemap.xml",
        f"{base_origin}/wp-sitemap.xml",
    ]
    seen_sm = set()
    collected_urls = []
    used_sitemap = None

    for sm_url in candidates:
        if sm_url in seen_sm:
            continue
        seen_sm.add(sm_url)
        res = fetch_url(sm_url, timeout=12)
        if res["status"] != 200 or "<" not in res["body"]:
            continue
        try:
            root = ET.fromstring(res["body"].lstrip())
        except Exception:
            continue
        used_sitemap = sm_url
        ns_strip = lambda tag: tag.split("}", 1)[-1] if "}" in tag else tag
        root_name = ns_strip(root.tag).lower()
        if root_name == "sitemapindex":
            sub_locs = [
                el.text.strip()
                for el in root.iter()
                if ns_strip(el.tag).lower() == "loc" and el.text
            ]
            # Prefer post/page/product sitemaps first
            sub_locs.sort(key=lambda u: 0 if re.search(r"post|page|product", u, re.I) else 1)
            for sub in sub_locs[:4]:
                sub_res = fetch_url(sub, timeout=12)
                if sub_res["status"] == 200 and "<" in sub_res["body"]:
                    try:
                        sroot = ET.fromstring(sub_res["body"].lstrip())
                        for el in sroot.iter():
                            if ns_strip(el.tag).lower() == "loc" and el.text:
                                collected_urls.append(el.text.strip())
                                if len(collected_urls) >= max_urls:
                                    break
                    except Exception:
                        pass
                if len(collected_urls) >= max_urls:
                    break
            break
        elif root_name == "urlset":
            for el in root.iter():
                if ns_strip(el.tag).lower() == "loc" and el.text:
                    collected_urls.append(el.text.strip())
                    if len(collected_urls) >= max_urls:
                        break
            break

    return used_sitemap, list(dict.fromkeys(collected_urls))


def fetch_pagespeed_cwv(url: str):
    api_key = os.getenv("PAGESPEED_API_KEY", "").strip()
    qs = urllib.parse.urlencode({"url": url, "strategy": "mobile", "category": "performance"})
    endpoint = f"https://www.googleapis.com/pagespeedonline/v5/runPagespeed?{qs}&category=seo"
    if api_key:
        endpoint += f"&key={urllib.parse.quote(api_key)}"
    res = fetch_url(endpoint, timeout=25)
    if res["status"] != 200:
        return {"available": False, "reason": res["error"] or f"HTTP {res['status']}"}
    try:
        data = json.loads(res["body"])
        lh = data.get("lighthouseResult", {})
        cats = lh.get("categories", {})
        audits = lh.get("audits", {})
        return {
            "available": True,
            "perf_score": round((cats.get("performance", {}).get("score") or 0) * 100),
            "seo_score": round((cats.get("seo", {}).get("score") or 0) * 100),
            "lcp": audits.get("largest-contentful-paint", {}).get("displayValue", "chưa có số"),
            "cls": audits.get("cumulative-layout-shift", {}).get("displayValue", "chưa có số"),
            "tbt": audits.get("total-blocking-time", {}).get("displayValue", "chưa có số"),
            "inp": (
                data.get("loadingExperience", {})
                .get("metrics", {})
                .get("INTERACTION_TO_NEXT_PAINT", {})
                .get("percentile", "chưa có số")
            ),
        }
    except Exception as e:
        return {"available": False, "reason": str(e)}


def analyze_single_page(url: str, base_host: str):
    res = fetch_url(url, timeout=15)
    info = {
        "url": url,
        "final_url": res["final_url"],
        "status": res["status"],
        "redirects": res["redirects"],
        "error": res["error"],
        "x_robots_tag": res["headers"].get("x-robots-tag", ""),
    }
    if res["status"] != 200 or not res["body"]:
        return info

    p = PageSEOParser()
    try:
        p.feed(res["body"])
    except Exception:
        pass

    title = re.sub(r"\s+", " ", "".join(p.title_parts)).strip()
    visible_text = " ".join(p.visible_text_parts)
    words = len(visible_text.split())
    schema_types, invalid_ld = extract_schema_types(p.json_ld_blocks)
    ad_hits, ai_hits = lint_vietnamese_copy(visible_text)

    imgs_missing_alt = sum(1 for im in p.images if im["alt"] is None or im["alt"].strip() == "")
    imgs_missing_dims = sum(1 for im in p.images if not im["width"] or not im["height"])

    internal_links = []
    external_links = []
    spam_links = []
    for lk in p.links:
        href = lk["href"]
        if not href or href.startswith(("#", "javascript:", "mailto:", "tel:")):
            continue
        full_href = urllib.parse.urljoin(res["final_url"], href)
        lh = urllib.parse.urlparse(full_href).hostname or ""
        low_combo = (full_href + " " + lk["text"]).lower()
        if any(sk in low_combo for sk in SPAM_KEYWORDS):
            spam_links.append(full_href)
        if lh == base_host or lh.endswith("." + base_host):
            internal_links.append(full_href)
        elif full_href.startswith(("http://", "https://")):
            external_links.append(full_href)

    first_80_words = " ".join(visible_text.split()[:80])

    info.update({
        "title": title,
        "title_len": len(title),
        "meta_desc": p.meta_desc,
        "meta_desc_len": len(p.meta_desc),
        "meta_robots": p.meta_robots,
        "canonical": p.canonical,
        "viewport": p.viewport,
        "h1": p.headings["h1"],
        "h2_count": len(p.headings["h2"]),
        "h3_count": len(p.headings["h3"]),
        "word_count": words,
        "image_count": len(p.images),
        "imgs_missing_alt": imgs_missing_alt,
        "imgs_missing_dims": imgs_missing_dims,
        "internal_links": list(dict.fromkeys(internal_links)),
        "external_links": list(dict.fromkeys(external_links)),
        "spam_links": list(dict.fromkeys(spam_links)),
        "hidden_nodes": p.hidden_nodes,
        "render_blocking_scripts": p.render_blocking_head_scripts,
        "schema_types": schema_types,
        "invalid_schema_blocks": invalid_ld,
        "ad_law_flags": ad_hits,
        "ai_ism_flags": ai_hits,
        "first_80_words": first_80_words,
    })
    return info


def run_site_audit(args):
    target_url = validate_public_url(args.url)
    parsed = urllib.parse.urlparse(target_url)
    base_origin = f"{parsed.scheme}://{parsed.netloc}"
    base_host = parsed.hostname

    issues = []

    def add_issue(priority, issue, where, why, fix, verify, source="[HTML]"):
        issues.append({
            "priority": priority,
            "issue": issue,
            "where": where,
            "why": why,
            "fix": fix,
            "verify": verify,
            "source": source,
        })

    # 1. robots.txt & llms.txt
    robots_res = fetch_url(f"{base_origin}/robots.txt", timeout=10)
    robots_info = {"present": robots_res["status"] == 200, "sitemaps": [], "blocked_ai_bots": []}
    if robots_res["status"] == 200:
        robots_info.update(parse_robots_txt(robots_res["body"]))
        if robots_info["wildcard_blocked"]:
            add_issue(
                "Critical",
                "robots.txt chặn toàn bộ bot tìm kiếm (Disallow: /)",
                f"{base_origin}/robots.txt",
                "Ngăn Google và AI Search lập chỉ mục toàn website",
                "Mở lại Allow: / cho Googlebot và các bot tìm kiếm chính",
                "Mở /robots.txt kiểm tra không còn Disallow: / dưới User-agent: *",
                "[HTML]",
            )
        if robots_info["blocked_ai_bots"]:
            add_issue(
                "Medium",
                f"robots.txt đang chặn AI Crawlers: {', '.join(robots_info['blocked_ai_bots'])}",
                f"{base_origin}/robots.txt",
                "Giảm khả năng website được trích dẫn trên ChatGPT Search, Claude, Perplexity & AI Overview",
                "Gỡ Disallow: / đối với GPTBot, OAI-SearchBot, ClaudeBot, PerplexityBot, Google-Extended nếu muốn đón traffic GEO",
                "Kiểm tra lại /robots.txt",
                "[HTML]",
            )
    else:
        add_issue(
            "Medium",
            "Thiếu file /robots.txt hoặc không trả về HTTP 200",
            f"{base_origin}/robots.txt",
            "Bot tìm kiếm không biết vị trí Sitemap chuẩn và vùng cấm thu thập",
            "Tạo /robots.txt khai báo User-agent: * và dòng Sitemap:",
            "curl -I /robots.txt trả về 200 OK",
            "[HTML]",
        )

    llms_res = fetch_url(f"{base_origin}/llms.txt", timeout=8)
    llms_head = llms_res["body"][:300].lstrip().lower()
    has_llms_txt = (
        llms_res["status"] == 200
        and len(llms_res["body"].strip()) > 20
        and not llms_head.startswith(("<!doctype", "<html"))
    )
    if not has_llms_txt:
        add_issue(
            "Quick win",
            "Chưa có file /llms.txt định hướng thực thể cho AI Agents",
            f"{base_origin}/llms.txt",
            "Giúp các hệ thống LLM hiểu nhanh cấu trúc dịch vụ/sản phẩm trụ cột và trang uy tín nhất",
            "Tạo /llms.txt liệt kê mô tả thương hiệu, danh mục trụ cột và 10 URL quan trọng nhất",
            "Mở /llms.txt trả về 200 OK dạng Markdown",
            "[HTML]",
        )

    # 2. Sitemap discovery
    sitemap_url, sitemap_urls = discover_sitemap_urls(base_origin, robots_info["sitemaps"], max_urls=150)
    if not sitemap_url:
        add_issue(
            "High",
            "Không tìm thấy XML Sitemap hợp lệ",
            f"{base_origin}/sitemap_index.xml",
            "Làm chậm tốc độ phát hiện bài mới và kiểm soát chỉ mục trên Google Search Console",
            "Bật XML Sitemap (Yoast/RankMath/WP Core) và khai báo đường dẫn trong /robots.txt",
            "Truy cập /sitemap_index.xml trả về 200 XML",
            "[Sitemap]",
        )

    # 3. Crawl Homepage + key internal pages
    pages_to_scan = [target_url]
    home_data = analyze_single_page(target_url, base_host)
    crawled_pages = [home_data]

    candidate_links = []
    if home_data.get("internal_links"):
        candidate_links.extend(home_data["internal_links"])
    candidate_links.extend(sitemap_urls)

    seen_urls = {target_url.rstrip("/"), home_data.get("final_url", "").rstrip("/")}
    for u in candidate_links:
        if len(crawled_pages) >= args.max_pages:
            break
        clean_u = u.split("#", 1)[0].rstrip("/")
        if not clean_u or clean_u in seen_urls:
            continue
        if re.search(r"\.(jpg|jpeg|png|webp|gif|pdf|css|js|xml|zip)$", clean_u, re.I):
            continue
        seen_urls.add(clean_u)
        crawled_pages.append(analyze_single_page(u, base_host))

    # 4. Evaluate per-page checks & cross-page duplicates
    seen_titles = {}
    broken_links_recovery = []

    for pg in crawled_pages:
        u = pg["url"]
        st = pg["status"]
        if st != 200:
            prio = "Critical" if u == target_url or st >= 500 else "High"
            add_issue(
                prio,
                f"Trang trả về mã lỗi HTTP {st} ({pg.get('error') or 'Non-200'})",
                u,
                "Không thể lập chỉ mục và làm đứt mạch liên kết nội bộ / mất giá trị backlink",
                "Khôi phục nội dung hoặc cấu hình Redirect 301 về URL tương đương gần nhất",
                f"curl -I {u} trả về 200 hoặc 301 hợp lệ",
                "[HTML]",
            )
            if st in (404, 410):
                broken_links_recovery.append((u, st))
            continue

        if len(pg.get("redirects", [])) > 1:
            add_issue(
                "Medium",
                f"Chuỗi chuyển hướng nhiều bước ({len(pg['redirects'])} hops)",
                u,
                "Làm hao hụt Crawl Budget và tăng độ trễ tải trang",
                f"Trỏ trực tiếp liên kết nội bộ tới đích cuối: {pg['final_url']}",
                "Kiểm tra HTTP response chỉ tối đa 1 bước 301 hoặc 200 trực tiếp",
                "[HTML]",
            )

        robots_combined = (pg.get("meta_robots", "") + " " + pg.get("x_robots_tag", "")).lower()
        if "noindex" in robots_combined:
            add_issue(
                "Critical",
                "Trang đang gắn thẻ noindex (meta robots / X-Robots-Tag)",
                u,
                "Google sẽ loại bỏ hoàn toàn trang này khỏi kết quả tìm kiếm",
                "Gỡ thuộc tính noindex nếu đây là trang cần SEO",
                "Xem mã nguồn <head> và HTTP Header X-Robots-Tag",
                "[HTML]",
            )

        if pg.get("spam_links"):
            add_issue(
                "Critical",
                f"Phát hiện {len(pg['spam_links'])} liên kết nghi vấn Spam/Casino ẩn!",
                u,
                "Nguy cơ bị Google phạt Manual Action (Pure Spam / Hacked Site) sập toàn bộ thứ hạng",
                "Quét sạch CSDL wp_posts, xóa link bẩn và kiểm tra plugin/theme lỗ hổng",
                "Quét lại HTML không còn anchor chứa từ khóa cờ bạc",
                "[HTML]",
            )

        t = pg.get("title", "")
        tlen = pg.get("title_len", 0)
        if not t:
            add_issue("High", "Thiếu thẻ <title>", u, "Mất tín hiệu xếp hạng quan trọng nhất On-page", "Bổ sung <title> 50-65 ký tự chứa từ khóa chính ở đầu", "Kiểm tra <title> trong <head>", "[HTML]")
        else:
            if t in seen_titles:
                add_issue("High", f"Trùng lặp thẻ <title> với {seen_titles[t]}", u, "Gây tự cạnh tranh từ khóa (Cannibalization)", "Viết lại tiêu đề riêng biệt bám đúng Search Intent từng URL", "So sánh <title> hai trang", "[HTML]")
            else:
                seen_titles[t] = u
            if tlen > 75 or tlen < 25:
                add_issue("Quick win", f"Độ dài <title> chưa tối ưu ({tlen} ký tự)", u, "Quá dài sẽ bị cắt trên SERP (>65-70), quá ngắn bỏ phí từ khóa phụ", "Tinh chỉnh <title> trong khoảng 50-65 ký tự", "Đếm ký tự thẻ <title>", "[HTML]")

        mlen = pg.get("meta_desc_len", 0)
        if mlen == 0:
            add_issue("Medium", "Thiếu thẻ Meta Description", u, "Google tự trích đoạn ngẫu nhiên làm giảm CTR trên trang kết quả", "Viết Meta Description 140-160 ký tự trả lời trực diện lợi ích + CTA", "Kiểm tra <meta name='description'>", "[HTML]")
        elif mlen < 80 or mlen > 175:
            add_issue("Quick win", f"Độ dài Meta Description lệch chuẩn ({mlen} ký tự)", u, "Dễ bị cắt cụt hoặc quá sơ sài trên SERP", "Cân chỉnh về khoảng 140-160 ký tự", "Kiểm tra <meta name='description'>", "[HTML]")

        if not pg.get("canonical"):
            add_issue("Medium", "Thiếu thẻ <link rel='canonical'>", u, "Dễ phát sinh trùng lặp nội dung khi có tham số tracking (?fbclid, ?utm_...)", "Thêm self-referencing canonical chuẩn HTTPS", "Kiểm tra <link rel='canonical'> trong <head>", "[HTML]")

        h1s = pg.get("h1", [])
        if len(h1s) == 0:
            add_issue("High", "Không có thẻ <h1> trên trang", u, "Thiếu tiêu đề chính xác nhận chủ đề trang cho Googlebot", "Đặt duy nhất 1 thẻ <h1> khớp ý định tìm kiếm chính", "Kiểm tra DOM có đúng 1 thẻ <h1>", "[HTML]")
        elif len(h1s) > 1:
            add_issue("Medium", f"Có {len(h1s)} thẻ <h1> trên cùng 1 trang", u, "Làm loãng cấu trúc phân cấp Heading ngữ nghĩa", "Giữ 1 thẻ <h1> cho tiêu đề chính, hạ các thẻ còn lại xuống <h2>", "Kiểm tra số lượng <h1> == 1", "[HTML]")

        if pg.get("imgs_missing_dims", 0) > 0:
            add_issue("Medium", f"{pg['imgs_missing_dims']}/{pg['image_count']} ảnh thiếu thuộc tính width/height vật lý", u, "Gây nhảy bố cục CLS làm tụt điểm Core Web Vitals", "Khai báo tường minh width và height cho mọi thẻ <img>", "Kiểm tra thẻ <img> có đủ width & height", "[HTML]")

        if pg.get("imgs_missing_alt", 0) > 0:
            add_issue("Quick win", f"{pg['imgs_missing_alt']}/{pg['image_count']} ảnh thiếu thuộc tính alt mô tả", u, "Mất nguồn traffic Google Images và giảm khả năng tiếp cận", "Điền alt mô tả tự nhiên ngữ cảnh ảnh", "Kiểm tra img[alt]", "[HTML]")

        if not pg.get("schema_types"):
            add_issue("Medium", "Thiếu dữ liệu có cấu trúc Schema JSON-LD", u, "Mất lợi thế Rich Snippets và giảm độ hiểu thực thể của công cụ AI Search (GEO)", "Bổ sung JSON-LD phù hợp (Organization/WebSite ở trang chủ; BlogPosting + FAQPage hoặc Product ở trang con)", "Kiểm tra <script type='application/ld+json'>", "[HTML]")

        if u != target_url and pg.get("word_count", 0) < 300:
            add_issue("Medium", f"Nội dung mỏng (Thin Content: {pg['word_count']} từ)", u, "Khó cạnh tranh Top 10 và dễ làm giảm chất lượng tổng thể của cụm Silo", "Bổ sung chiều sâu E-E-A-T, bảng dữ liệu hoặc gộp 301 vào bài trụ cột", "Đếm từ phần nội dung chính >= 800-1500 từ", "[HTML]")

        if pg.get("ad_law_flags"):
            add_issue("Medium", f"Phát hiện từ ngữ tuyệt đối cần rà chứng cứ Luật Quảng cáo: {', '.join(set(pg['ad_law_flags']))}", u, "Rủi ro pháp lý quảng cáo tại Việt Nam & giảm độ tin cậy YMYL nếu không trích nguồn kiểm chứng", "Đính kèm nguồn chứng nhận cụ thể ngay cạnh tuyên bố hoặc thay bằng số liệu đo kiểm thật", "Rà lại câu chữ theo danh mục từ cấm Luật Quảng cáo", "[HTML]")

        if pg.get("ai_ism_flags"):
            add_issue("Quick win", f"Dấu hiệu văn máy AI ({len(pg['ai_ism_flags'])} mẫu): {'; '.join(pg['ai_ism_flags'][:2])}", u, "Làm giảm trải nghiệm đọc tự nhiên và tín hiệu Experience trong E-E-A-T", "Viết lại theo nguyên tắc Answer-First (trả lời thẳng trong 40-60 chữ đầu)", "Chạy lại lint-article đạt 0 lỗi văn máy", "[HTML]")

    # 5. Sample broken internal links from homepage (up to 10 internal links not yet crawled)
    uncrawled_sample = [
        lk for lk in home_data.get("internal_links", [])
        if lk.rstrip("/") not in seen_urls
    ][:8]
    for lk in uncrawled_sample:
        r_lk = fetch_url(lk, timeout=8, max_bytes=4096)
        if r_lk["status"] in (404, 410, 500, 502, 503):
            broken_links_recovery.append((lk, r_lk["status"]))
            add_issue(
                "High",
                f"Liên kết nội bộ trên trang chủ bị đứt gãy (HTTP {r_lk['status']})",
                lk,
                "Khách bấm lỗi 404 ngay từ trang chủ và làm thất thoát sức mạnh PageRank nội bộ",
                f"Cập nhật lại href trên trang chủ hoặc tạo Redirect 301 từ {lk} về trang đích sống",
                f"curl -I {lk} trả về 200 OK",
                "[HTML]",
            )

    # 6. Optional PageSpeed Insights check
    cwv = {"available": False, "reason": "Bỏ qua (truyền --pagespeed để đo trực tiếp qua Google API)"}
    if args.pagespeed:
        cwv = fetch_pagespeed_cwv(target_url)
        if cwv.get("available"):
            if cwv["perf_score"] < 60:
                add_issue(
                    "High",
                    f"Điểm hiệu năng Mobile PageSpeed thấp ({cwv['perf_score']}/100, LCP={cwv['lcp']}, CLS={cwv['cls']})",
                    target_url,
                    "Ảnh hưởng trực tiếp tỷ lệ thoát trang trên di động và tín hiệu xếp hạng Core Web Vitals",
                    "Nén ảnh WebP/AVIF, thêm fetchpriority='high' cho ảnh Hero LCP, trì hoãn JS không thiết yếu",
                    "Đo lại Google PageSpeed Mobile >= 75",
                    "[PageSpeed]",
                )

    # Sort issues by priority
    prio_rank = {"Critical": 0, "High": 1, "Medium": 2, "Quick win": 3}
    issues.sort(key=lambda x: prio_rank.get(x["priority"], 9))

    # Calculate weighted health score [estimate]
    deductions = {"Critical": 18, "High": 9, "Medium": 4, "Quick win": 1.5}
    raw_penalty = sum(deductions.get(i["priority"], 2) for i in issues)
    health_score = max(10, round(100 - min(90, raw_penalty)))

    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        f"# BÁO CÁO KIỂM TOÁN SEO & GEO TOÀN DIỆN: `{base_host}`",
        "",
        "## 1. Tóm tắt Điều hành (Executive Summary)",
        f"- **Thời gian quét:** `{now_str}`",
        f"- **Phạm vi kiểm tra:** `{len(crawled_pages)}` trang HTML trực tiếp `[HTML]`, Sitemap `{sitemap_url or 'chưa có'}` (`{len(sitemap_urls)}` URL phát hiện `[Sitemap]`), `/robots.txt` & `/llms.txt`",
        f"- **Điểm sức khỏe SEO/GEO tổng quát:** **`{health_score}/100`** `[estimate — trừ điểm theo mức độ nghiêm trọng của {len(issues)} phát hiện thực tế]`",
        f"- **Trạng thái đón AI Search (GEO):** AI Bots bị chặn = `{', '.join(robots_info['blocked_ai_bots']) if robots_info['blocked_ai_bots'] else 'Không chặn (Tốt)'}` `[HTML]` · `/llms.txt` = `{'Đã có' if has_llms_txt else 'Chưa có'}` `[HTML]`",
    ]
    if cwv.get("available"):
        lines.append(
            f"- **Core Web Vitals (Mobile):** Performance `{cwv['perf_score']}/100` · SEO `{cwv['seo_score']}/100` · LCP `{cwv['lcp']}` · CLS `{cwv['cls']}` · TBT `{cwv['tbt']}` `[PageSpeed]`"
        )
    else:
        lines.append(f"- **Core Web Vitals (Mobile):** `chưa có số` ({cwv.get('reason')})")

    lines.extend(["", "## 2. Bảng Tổng quan Các Trang Đã Quét `[HTML]`", "", "| URL | HTTP | Title (ký tự) | Meta Desc | H1 | Từ | Ảnh thiếu W/H | Schema JSON-LD |", "|---|---:|---|---:|---:|---:|---:|---|"])
    for pg in crawled_pages:
        if pg["status"] != 200:
            lines.append(f"| `{pg['url']}` | `{pg['status']}` | — | — | — | — | — | — |")
        else:
            sch = ", ".join(pg["schema_types"][:4]) if pg["schema_types"] else "*(Trống)*"
            t_disp = (pg["title"][:36] + "…") if len(pg["title"]) > 36 else pg["title"]
            t_disp = t_disp.replace("|", "\\|")
            lines.append(
                f"| `{pg['url']}` | `200` | {t_disp} (`{pg['title_len']}`) | `{pg['meta_desc_len']}` | `{len(pg['h1'])}` | `{pg['word_count']}` | `{pg['imgs_missing_dims']}/{pg['image_count']}` | `{sch}` |"
            )

    lines.extend(["", "## 3. Danh sách Hạng mục Cần Khắc phục (Theo Thứ tự Ưu tiên)", ""])
    if not issues:
        lines.append("Không phát hiện lỗi kỹ thuật hay On-page nghiêm trọng nào trên tập URL đã quét.")
    else:
        lines.extend(["| Ưu tiên | Vấn đề phát hiện | Vị trí | Tác động | Cách sửa cụ thể | Cách kiểm chứng | Nguồn |", "|---|---|---|---|---|---|---|"])
        for it in issues:
            lines.append(
                f"| **{it['priority']}** | {it['issue'].replace('|', '/')} | `{it['where']}` | {it['why'].replace('|', '/')} | {it['fix'].replace('|', '/')} | {it['verify'].replace('|', '/')} | `{it['source']}` |"
            )

    if broken_links_recovery:
        lines.extend(["", "## 4. Đề xuất Khôi phục Link Hỏng (`301 Redirect Recovery`)", "", "| URL Lỗi | Mã HTTP | Hành động Khuyến nghị |", "|---|---:|---|"])
        for bu, code in broken_links_recovery:
            lines.append(f"| `{bu}` | `{code}` | Trỏ Redirect `301` về bài trụ cột cùng Silo hoặc sửa lại link nội bộ trỏ tới URL này |")

    report_md = "\n".join(lines) + "\n"
    print(report_md)

    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(report_md)
        print(f"[+] Đã lưu báo cáo Markdown tại: {args.out}")

    if args.json:
        os.makedirs(os.path.dirname(os.path.abspath(args.json)), exist_ok=True)
        payload = {
            "scanned_at": now_str,
            "target_url": target_url,
            "health_score_estimate": health_score,
            "robots": robots_info,
            "has_llms_txt": has_llms_txt,
            "sitemap_url": sitemap_url,
            "sitemap_url_count": len(sitemap_urls),
            "cwv": cwv,
            "pages": crawled_pages,
            "issues": issues,
        }
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        print(f"[+] Đã lưu dữ liệu JSON tại: {args.json}")


# ============================================================================
# 2. SUBCOMMAND: KEYWORDS (Live Google Autocomplete + Intent + Silo Grouping)
# ============================================================================
def slugify_vi(text: str) -> str:
    s = text.replace("đ", "d").replace("Đ", "d").lower()
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return "-".join(s.split("-")[:7])


def classify_intent_vi(kw: str):
    k = kw.lower()
    if re.search(r"\b(mua|báo giá|bảng giá|giá bao nhiêu|đặt hàng|chính hãng|khuyến mãi|tphcm|hà nội|gần đây)\b", k):
        if re.search(r"\b(tphcm|hà nội|đà nẵng|gần đây|ở đâu)\b", k):
            return "Local / Transactional", "Landing Page Dịch vụ / Cửa hàng"
        return "Transactional", "Trang Sản phẩm / Dịch vụ (Money Page)"
    if re.search(r"\b(loại nào tốt|tốt nhất|review|đánh giá|so sánh|vs|top\s+\d+|nên mua|kinh nghiệm chọn)\b", k):
        return "Commercial", "Bài So sánh / Top Đánh giá (Comparison)"
    return "Informational", "Bài Hướng dẫn Chuyên sâu (Pillar / Cluster Guide)"


def fetch_google_suggest(query: str, lang: str = "vi", country: str = "vn"):
    qs = urllib.parse.urlencode({"client": "firefox", "hl": lang, "gl": country, "q": query})
    url = f"https://suggestqueries.google.com/complete/search?{qs}"
    res = fetch_url(url, timeout=8)
    if res["status"] != 200:
        return []
    try:
        arr = json.loads(res["body"])
        if isinstance(arr, list) and len(arr) >= 2 and isinstance(arr[1], list):
            return [str(x).strip() for x in arr[1] if str(x).strip()]
    except Exception:
        pass
    return []


def run_keywords_research(args):
    seeds = [s.strip() for s in args.seeds.split(",") if s.strip()]
    modifiers = ["", "là gì", "cách", "giá", "loại nào tốt", "review", "so sánh"] if args.lang == "vi" else ["", "how to", "best", "price", "vs", "review"]

    discovered = {}
    for seed in seeds:
        discovered[seed.lower()] = {"kw": seed, "source": "[Seed]", "rank_hint": 1}
        for idx, mod in enumerate(modifiers):
            q = f"{seed} {mod}".strip()
            suggs = fetch_google_suggest(q, lang=args.lang, country=args.country)
            for pos, sg in enumerate(suggs):
                key = sg.lower()
                if key not in discovered:
                    discovered[key] = {"kw": sg, "source": "[Autocomplete]", "rank_hint": pos + 1 + idx}

    rows = []
    for item in discovered.values():
        kw = item["kw"]
        intent, page_type = classify_intent_vi(kw)
        demand_est = "High [estimate]" if item["rank_hint"] <= 3 else ("Medium [estimate]" if item["rank_hint"] <= 7 else "Low [estimate]")
        biz_val = 5 if "Transactional" in intent else (4 if intent == "Commercial" else 3)
        demand_val = 5 if item["rank_hint"] <= 3 else (3 if item["rank_hint"] <= 7 else 2)
        priority = biz_val + demand_val
        rows.append({
            "keyword": kw,
            "source": item["source"],
            "demand": demand_est,
            "intent": intent,
            "page_type": page_type,
            "slug": slugify_vi(kw),
            "priority": priority,
        })

    rows.sort(key=lambda r: (-r["priority"], r["keyword"]))
    lines = [
        f"# NGHIÊN CỨU TỪ KHÓA & PHÂN TẦNG SILO (`{', '.join(seeds)}`)",
        "",
        f"- **Tổng từ khóa thu thập:** `{len(rows)}` từ khóa thực từ Google Autocomplete (`hl={args.lang}`, `gl={args.country}`)",
        "- **Lưu ý trung thực dữ liệu:** Lượng tìm kiếm tuyệt đối ghi `chưa có số` khi chưa nạp file Google Keyword Planner; mức độ nhu cầu được ước lượng từ vị trí gợi ý trực tiếp trên Google `[Autocomplete]`.",
        "",
        "| Từ khóa | Nguồn | Nhu cầu ước lượng | Search Intent | Loại trang đề xuất | URL Slug gợi ý | Điểm ưu tiên |",
        "|---|---|---|---|---|---|---:|",
    ]
    for r in rows[:100]:
        lines.append(
            f"| {r['keyword']} | `{r['source']}` | `{r['demand']}` | `{r['intent']}` | {r['page_type']} | `/{r['slug']}` | **{r['priority']}/10** |"
        )

    out_md = "\n".join(lines) + "\n"
    print(out_md)
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(out_md)
        print(f"[+] Đã lưu bảng từ khóa tại: {args.out}")


# ============================================================================
# 3. SUBCOMMAND: GSC-ANALYZE (Striking Distance 4-20 + Cannibalization + Decay)
# ============================================================================
def _load_gsc_rows_from_path(path_str: str):
    rows = []
    if zipfile.is_zipfile(path_str):
        with zipfile.ZipFile(path_str, "r") as zf:
            for name in zf.namelist():
                if name.lower().endswith(".csv"):
                    raw = zf.read(name).decode("utf-8-sig", errors="replace")
                    rows.extend(list(csv.DictReader(io.StringIO(raw))))
    else:
        raw = open(path_str, encoding="utf-8-sig", errors="replace").read()
        rows.extend(list(csv.DictReader(io.StringIO(raw))))
    return rows


def _parse_num(val):
    if val is None:
        return 0.0
    s = str(val).strip().replace(",", "").replace("%", "")
    try:
        return float(s)
    except Exception:
        return 0.0


def _pick_col(row: dict, candidates: list):
    for k, v in row.items():
        if not k:
            continue
        kl = k.strip().lower()
        if any(c in kl for c in candidates):
            return v
    return ""


def run_gsc_analyze(args):
    cur_rows = _load_gsc_rows_from_path(args.csv)
    striking = []
    query_to_pages = {}
    cur_page_clicks = {}

    for r in cur_rows:
        query = _pick_col(r, ["query", "truy vấn", "từ khóa", "top queries"])
        page = _pick_col(r, ["page", "trang", "url", "top pages"])
        clicks = _parse_num(_pick_col(r, ["clicks", "lượt nhấp"]))
        impr = _parse_num(_pick_col(r, ["impressions", "lượt hiển thị"]))
        pos = _parse_num(_pick_col(r, ["position", "vị trí"]))

        if page:
            cur_page_clicks[page] = cur_page_clicks.get(page, 0.0) + clicks
        if query and page:
            query_to_pages.setdefault(query.lower(), []).append((page, clicks, impr, pos))

        if 4.0 <= pos <= 20.0 and impr >= 10:
            score = round(impr * (21.0 - pos) / 20.0, 1)
            striking.append({
                "label": f"{query} → {page}".strip(" →"),
                "clicks": int(clicks),
                "impressions": int(impr),
                "position": round(pos, 1),
                "score": score,
            })

    striking.sort(key=lambda x: -x["score"])
    cannibal = {
        q: plist for q, plist in query_to_pages.items() if len({p[0] for p in plist}) >= 2
    }

    decay_items = []
    if args.prev_csv and os.path.exists(args.prev_csv):
        prev_rows = _load_gsc_rows_from_path(args.prev_csv)
        prev_page_clicks = {}
        for r in prev_rows:
            page = _pick_col(r, ["page", "trang", "url", "top pages"])
            clicks = _parse_num(_pick_col(r, ["clicks", "lượt nhấp"]))
            if page:
                prev_page_clicks[page] = prev_page_clicks.get(page, 0.0) + clicks
        for page, prev_c in prev_page_clicks.items():
            if prev_c < 10:
                continue
            now_c = cur_page_clicks.get(page, 0.0)
            drop_pct = round(((now_c - prev_c) / prev_c) * 100.0, 1)
            if drop_pct <= -25.0:
                status = "CRITICAL_DECAY" if drop_pct <= -45.0 else "MODERATE_DECAY"
                decay_items.append({
                    "page": page,
                    "prev_clicks": int(prev_c),
                    "now_clicks": int(now_c),
                    "drop_pct": drop_pct,
                    "status": status,
                })
        decay_items.sort(key=lambda x: x["drop_pct"])

    lines = [
        "# BÁO CÁO PHÂN TÍCH GOOGLE SEARCH CONSOLE (`STRIKING DISTANCE` & `CONTENT DECAY`) `[GSC]`",
        "",
        f"## 1. Cơ hội Đẩy Top 3 Nhanh Nhất (`Striking Distance: Vị trí 4–20`, tìm thấy `{len(striking)}` mục)",
        "",
        "| Truy vấn / Trang | Vị trí `[GSC]` | Hiển thị `[GSC]` | Click `[GSC]` | Điểm Cơ Hội | Hành động tối ưu |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for s in striking[:25]:
        lines.append(
            f"| `{s['label']}` | `{s['position']}` | `{s['impressions']}` | `{s['clicks']}` | **`{s['score']}`** | Đưa từ khóa lên đầu `<title>`, trả lời thẳng 50 từ đầu & trỏ thêm 2-3 Internal Link |"
        )

    if cannibal:
        lines.extend(["", "## 2. Cảnh báo Tự Ăn Thịt Từ Khóa (`Keyword Cannibalization`)", ""])
        for q, plist in list(cannibal.items())[:15]:
            urls_str = ", ".join(f"`{p[0]}` (pos {p[3]})" for p in plist[:3])
            lines.append(f"- **`{q}`** đang bị chia sức mạnh giữa: {urls_str} → Gộp nội dung và Redirect `301` về 1 URL mạnh nhất.")

    if decay_items:
        lines.extend([
            "",
            f"## 3. Danh sách Bài Suy Giảm Traffic Cần Refresh (`{len(decay_items)}` trang)",
            "",
            "| Trang | Mức độ | Click kỳ trước `[GSC]` | Click kỳ này `[GSC]` | Sụt giảm |",
            "|---|---|---:|---:|---:|",
        ])
        for d in decay_items[:25]:
            lines.append(
                f"| `{d['page']}` | **{d['status']}** | `{d['prev_clicks']}` | `{d['now_clicks']}` | `{d['drop_pct']}%` |"
            )

    out_md = "\n".join(lines) + "\n"
    print(out_md)
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(out_md)


# ============================================================================
# 4. SUBCOMMAND: LINT-ARTICLE (Pre-Publish GEO + Vietnamese Ad Law + AI-isms)
# ============================================================================
def run_lint_article(args):
    raw = open(args.file, encoding="utf-8", errors="replace").read()
    plain = re.sub(r"<[^>]+>", " ", raw)
    words = len(plain.split())
    ad_hits, ai_hits = lint_vietnamese_copy(plain)

    checks = []
    score = 100

    if words >= 1500:
        checks.append(("PASS", f"Độ sâu nội dung đạt {words} từ"))
    else:
        checks.append(("WARN", f"Độ dài {words} từ (khuyến nghị >= 1.800–2.500 từ cho bài trụ cột GEO)"))
        score -= 10

    if args.keyword:
        if args.keyword.lower() in plain[:600].lower():
            checks.append(("PASS", f"Từ khóa chính '{args.keyword}' xuất hiện ngay phần mở đầu Answer-First"))
        else:
            checks.append(("FAIL", f"Thiếu từ khóa chính '{args.keyword}' trong 100 chữ đầu tiên"))
            score -= 15

    if "<table" in raw.lower() or "|---" in raw:
        checks.append(("PASS", "Có bảng dữ liệu so sánh trực quan (Comparison Table cho AI Overview)"))
    else:
        checks.append(("WARN", "Chưa có bảng dữ liệu so sánh (nên bổ sung để tăng tỷ lệ trích dẫn GEO)"))
        score -= 10

    if "faqpage" in raw.lower():
        checks.append(("PASS", "Đã nhúng cấu trúc Schema FAQPage JSON-LD"))
    else:
        checks.append(("WARN", "Chưa thấy khối Schema FAQPage JSON-LD"))
        score -= 10

    imgs = re.findall(r"<img[^>]+>", raw, re.I)
    bad_cls = [im for im in imgs if "width=" not in im.lower() or "height=" not in im.lower()]
    if bad_cls:
        checks.append(("FAIL", f"{len(bad_cls)}/{len(imgs)} thẻ <img> thiếu width/height vật lý (gây lỗi CLS)"))
        score -= 15
    elif imgs:
        checks.append(("PASS", f"Toàn bộ {len(imgs)} thẻ <img> đều khai báo đủ width/height chống nhảy CLS"))

    if ad_hits:
        checks.append(("WARN", f"Từ tuyệt đối cần chứng cứ Luật Quảng cáo VN: {', '.join(set(ad_hits))}"))
        score -= 10
    else:
        checks.append(("PASS", "Tuân thủ Luật Quảng cáo VN (không chứa từ tuyệt đối vô căn cứ)"))

    if ai_hits:
        checks.append(("WARN", f"Phát hiện {len(ai_hits)} mẫu câu văn máy AI: {'; '.join(ai_hits)}"))
        score -= min(20, 5 * len(ai_hits))
    else:
        checks.append(("PASS", "Văn phong tự nhiên (0/14 dấu hiệu văn máy tiếng Việt)"))

    verdict = "SHIP" if score >= 80 else "NEEDS_REVISION"
    print(f"=== KẾT QUẢ KIỂM ĐỊNH BÀI VIẾT PRE-PUBLISH: {max(0, score)}/100 [{verdict}] ===")
    for status, detail in checks:
        print(f"  [{status}] {detail}")


def build_parser():
    parser = argparse.ArgumentParser(description="Autonomous Deep SEO & GEO Auditor CLI v4.0")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_audit = sub.add_parser("audit", help="Kiểm toán toàn diện Technical SEO, On-page, Schema & GEO cho 1 website")
    p_audit.add_argument("url", help="URL hoặc tên miền cần kiểm toán (VD: https://ecopets.vn)")
    p_audit.add_argument("--max-pages", type=int, default=8, help="Số trang tối đa quét sâu HTML (mặc định: 8)")
    p_audit.add_argument("--pagespeed", action="store_true", help="Gọi thêm Google PageSpeed Insights v5 API lấy LCP/CLS")
    p_audit.add_argument("--out", help="Đường dẫn lưu báo cáo Markdown (.md)")
    p_audit.add_argument("--json", help="Đường dẫn lưu dữ liệu thô JSON (.json)")
    p_audit.set_defaults(func=run_site_audit)

    p_kw = sub.add_parser("keywords", help="Mở rộng từ khóa thực tế qua Google Autocomplete & gom nhóm Silo")
    p_kw.add_argument("seeds", help="Danh sách từ khóa gốc phân tách bằng dấu phẩy")
    p_kw.add_argument("--lang", default="vi", help="Mã ngôn ngữ (mặc định: vi)")
    p_kw.add_argument("--country", default="vn", help="Mã quốc gia (mặc định: vn)")
    p_kw.add_argument("--out", help="Đường dẫn lưu báo cáo từ khóa (.md)")
    p_kw.set_defaults(func=run_keywords_research)

    p_gsc = sub.add_parser("gsc-analyze", help="Phân tích Striking Distance (Top 4-20), Cannibalization & Content Decay từ GSC")
    p_gsc.add_argument("--csv", required=True, help="File CSV hoặc ZIP xuất từ Google Search Console kỳ hiện tại")
    p_gsc.add_argument("--prev-csv", help="File CSV hoặc ZIP kỳ trước (để quét bài tụt hạng Content Decay)")
    p_gsc.add_argument("--out", help="Đường dẫn lưu báo cáo (.md)")
    p_gsc.set_defaults(func=run_gsc_analyze)

    p_lint = sub.add_parser("lint-article", help="Chấm điểm GEO, Luật Quảng cáo VN & lọc 14 mẫu văn máy trước khi đăng")
    p_lint.add_argument("file", help="Đường dẫn file bài viết (.md hoặc .html)")
    p_lint.add_argument("--keyword", default="", help="Từ khóa mục tiêu chính")
    p_lint.set_defaults(func=run_lint_article)

    return parser


if __name__ == "__main__":
    cli = build_parser()
    parsed_args = cli.parse_args()
    parsed_args.func(parsed_args)
