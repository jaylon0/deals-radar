#!/usr/bin/env python3
"""Deals radar: query free public deal/freebie APIs (read-only, no key).

Sources (verified 2026-12-18):
  xianbao   https://new.xianbao.fun/api/v1/{feed,search,rank}  (60 req/min/IP)
  radar     https://radar.zichuanlan.top/api/items
  games     https://www.freesteamgames.now/api/offers
  indie     https://indieperks.dev/data.json
  llms      fulomi / wool.exskill / perq.sh / that.promo / aifree.dev llms.txt
All output is unverified leads: check the original/official page before
telling the user something is claimable. Never send user data to these APIs;
only the keyword the user asked to search.
"""
import argparse
import html
import json
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

UA = {"User-Agent": "Mozilla/5.0 deals-radar", "Accept": "application/json"}


def get(url, timeout=25):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def get_json(url):
    return json.loads(get(url))


def show(title, url="", extra=""):
    line = f"- {title}"
    if extra:
        line += f" | {extra}"
    if url:
        line += f"\n  {url}"
    print(line)


def xianbao_feed(limit):
    d = get_json(f"https://new.xianbao.fun/api/v1/feed?limit={limit}")
    print("## 线报酷最新")
    for it in d["data"]["items"]:
        show(it["title"], it.get("url", ""),
             f"{it.get('published_text','')} 价格={it.get('price')}")


def xianbao_search(q, limit):
    url = "https://new.xianbao.fun/api/v1/search?" + urllib.parse.urlencode(
        {"q": q, "limit": limit})
    d = get_json(url)
    print(f"## 线报酷搜索「{q}」共 {d['data']['total']} 条")
    for it in d["data"]["items"]:
        show(it["title"], it.get("url", ""),
             f"{it.get('published_text','')} 价格={it.get('price')}")


def xianbao_rank(limit):
    url = ("https://new.xianbao.fun/api/v1/rank?act=ershisixiaoshi"
           f"&limit={limit}")
    d = get_json(url)
    print("## 线报酷 24 小时榜")
    for it in d["data"]["items"]:
        show(it["title"], it.get("url", ""),
             f"评论={it.get('comments')} {it.get('published_text','')}")


def radar(limit, q=None, category=None):
    params = {"preset": "verified", "sort": "newest", "limit": limit}
    if q:
        params["search"] = q
        params.pop("preset")
    if category:
        params["category"] = category
    url = "https://radar.zichuanlan.top/api/items?" + urllib.parse.urlencode(params)
    d = get_json(url)
    print(f"## Resource Radar{' 搜索「'+q+'」' if q else ' 精选'} 共 {d.get('total')} 条")
    for it in d.get("items", []):
        show(it.get("title", ""), it.get("url", ""),
             f"{it.get('source_id','')} 分={it.get('score')} "
             f"领取={it.get('obtain')} 截止={it.get('expires_at')}")


def games(store=None):
    d = get_json("https://www.freesteamgames.now/api/offers")
    print(f"## 限免游戏（更新 {d.get('updatedAt')}，共 {d.get('count')}）")
    for o in d.get("offers", []):
        if store and o.get("store") != store:
            continue
        show(f"[{o.get('storeName')}] {o.get('title')}", o.get("claimUrl", ""),
             f"{o.get('category')} 截止={o.get('end')} 原价={o.get('originalPrice','')}")


def indie(q=None, limit=10):
    d = get_json("https://indieperks.dev/data.json")
    offers = d.get("offers", [])
    if q:
        ql = q.lower()
        offers = [o for o in offers
                  if ql in json.dumps(o, ensure_ascii=False).lower()]
    print(f"## IndiePerks{' 搜索「'+q+'」' if q else ''} 共 {len(offers)} 条"
          f"（数据日期 {d.get('generated')}）")
    for o in offers[:limit]:
        show(f"{o.get('name')} ({o.get('provider')})",
             o.get("url") or o.get("link") or "",
             f"{o.get('category')} {o.get('status')} {(o.get('summary') or '')[:90]}")


LLMS = {
    "fulomi": "https://fulomi.com/assets/llms.txt",
    "wool": "https://wool.exskill.com/llms.txt",
    "perq": "https://perq.sh/llms.txt",
    "thatpromo": "https://that.promo/llms.txt",
    "aifree": "https://aifree.dev/llms.txt",
}


def llms(name, q=None):
    text = get(LLMS[name])
    print(f"## {name} llms.txt（{len(text)} 字符）{LLMS[name]}")
    lines = [ln for ln in text.splitlines() if ln.strip()]
    if q:
        ql = q.lower()
        lines = [ln for ln in lines if ql in ln.lower()]
        print(f"含「{q}」共 {len(lines)} 行")
    for ln in lines[:40]:
        print(ln[:220])


def _local(tag):
    return tag.rsplit("}", 1)[-1]


def _child_text(el, names):
    for child in el:
        if _local(child.tag) in names:
            if _local(child.tag) == "link" and child.get("href"):
                return child.get("href")
            return "".join(child.itertext()).strip()
    return ""


def appstore(region="all", limit=10):
    """App Store 限免/降价：appstore-discounts 公开 RSS（MIT，上游每180分钟更新，
    数据源 iTunes Search API）。只读其 RSS，不装上游、不需账号。"""
    regions = ["cn", "us"] if region in ("", "all") else [region.lower()]
    for reg in regions:
        if reg not in ("cn", "us", "hk", "tw", "tr", "pt", "mo"):
            sys.exit(f"appstore 地区可选 cn/us/hk/tw/tr/pt/mo/all，收到 {reg}")
        url = ("https://raw.githubusercontent.com/appstore-discounts/"
               f"appstore-discounts/main/rss/{reg}.xml")
        root = ET.fromstring(get(url))
        entries = [e for e in root.iter() if _local(e.tag) in ("entry", "item")]
        rows = []
        for e in entries:
            title = _child_text(e, ("title",))
            low = title.lower()
            if any(k in low for k in ("welcome", "statistical", "ranking",
                                      "subscribe", "欢迎订阅", "统计数据")):
                continue
            link = _child_text(e, ("link",))
            date = _child_text(e, ("updated", "pubDate", "published", "date"))
            summary = _child_text(e, ("summary", "description", "content"))
            summary = html.unescape(re.sub(r"<[^>]+>", " ", summary))
            summary = re.sub(r"\s+", " ", summary).strip()
            # 优先摘出价格相关片段，避免整段 HTML 文本刷屏
            m = re.search(r"[^。\n]{0,60}(?:¥|\$|免费|Free|降价|discount)[^。\n]{0,80}",
                          summary, re.I)
            extra = (m.group(0).strip() if m else summary[:140])
            rows.append((title, link, f"{date[:19]} {extra}".strip()))
        print(f"## App Store 降价/限免 [{reg.upper()}] 共 {len(rows)} 条（RSS {url}）")
        for title, link, extra in rows[:limit]:
            show(title, link, extra)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cmd", choices=["today", "search", "games", "perks", "llms",
                                    "appstore"])
    p.add_argument("arg", nargs="?", default="")
    p.add_argument("--limit", type=int, default=10)
    a = p.parse_args()
    try:
        if a.cmd == "today":
            xianbao_rank(a.limit)
            radar(a.limit)
            games()
        elif a.cmd == "search":
            if not a.arg:
                sys.exit("search 需要关键词")
            xianbao_search(a.arg, a.limit)
            radar(a.limit, q=a.arg)
        elif a.cmd == "games":
            games(a.arg or None)
        elif a.cmd == "perks":
            indie(a.arg or None, a.limit)
        elif a.cmd == "appstore":
            appstore(a.arg or "all", a.limit)
        elif a.cmd == "llms":
            name, _, q = a.arg.partition(":")
            if name not in LLMS:
                sys.exit(f"llms 来源可选: {', '.join(LLMS)}，用法 llms perq:关键词")
            llms(name, q or None)
    except Exception as e:  # report, don't fabricate
        sys.exit(f"查询失败: {e}")


if __name__ == "__main__":
    main()
