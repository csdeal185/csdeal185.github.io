#!/usr/bin/env python3
"""data.json -> index.html

사용법:
  1) data.json 의 items 배열 맨 위에 새 상품을 추가한다.
  2) python3 build.py
  3) git add -A && git commit -m "add: 상품명" && git push
"""
import html
import json
import os
import sys
from datetime import date

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE_URL = "https://csdeal185.github.io/"
WEEKDAY = ["월", "화", "수", "목", "금", "토", "일"]
ALLOWED_URL_PREFIX = ("https://link.coupang.com/", "https://www.coupang.com/", "https://coupa.ng/")


def warn(msg):
    print("  ! " + msg, file=sys.stderr)


def fmt(n):
    return "{:,}".format(int(n))


def human_date(iso):
    y, m, d = (int(x) for x in iso.split("-"))
    return "{}월 {}일({})".format(m, d, WEEKDAY[date(y, m, d).weekday()])


def stamp_of(it):
    """상품의 가격 확인 시각을 '12.14 19:16 기준' 형태로."""
    raw = it.get("priceCheckedAt") or (it.get("added", "") + "T09:00")
    try:
        y, rest = raw.split("-", 1)
        mo, rest = rest.split("-", 1)
        d = rest[:2]
        hm = rest.split("T", 1)[1][:5] if "T" in rest else "09:00"
        return "{}.{} {} 기준".format(mo.lstrip("0") or "0", d, hm)
    except Exception:
        return ""


def main():
    with open(os.path.join(ROOT, "data.json"), encoding="utf-8") as f:
        data = json.load(f)

    brand = data["brand"]
    items = data["items"]
    if not items:
        sys.exit("data.json 의 items 가 비어 있습니다.")

    cards = []
    cats = []
    errors = []
    for i, it in enumerate(items, start=1):
        missing = [k for k in ("name", "note", "listPrice", "salePrice", "url", "image") if not it.get(k)]
        if missing:
            errors.append("{}번 항목 필드 누락: {}".format(i, ", ".join(missing)))
            continue
        lp, sp = int(it["listPrice"]), int(it["salePrice"])
        if sp >= lp:
            errors.append("{}번 항목: 할인가({})가 정가({})보다 낮지 않습니다.".format(i, fmt(sp), fmt(lp)))
        if not it["url"].startswith(ALLOWED_URL_PREFIX):
            warn("{}번 항목 URL이 쿠팡 제휴 링크가 아닙니다: {}".format(i, it["url"]))
        img_path = os.path.join(ROOT, it["image"])
        if not os.path.exists(img_path):
            errors.append("{}번 항목 이미지 없음: {}".format(i, it["image"]))

        rate = round((1 - sp / lp) * 100)
        name = html.escape(it["name"])
        cat = it.get("category", "추천템")
        first = i == 1
        search = " ".join([it["name"], cat, it.get("note", "")]).lower()
        cats.append(cat)
        cards.append(
            '      <article class="item" data-cat="{cat}" data-search="{search}">\n'
            '        <a class="item-link" href="{url}" target="_blank" rel="sponsored noopener noreferrer" aria-label="{name}">\n'
            '          <span class="thumb">\n'
            '            <img src="{img}" alt="{name}" width="86" height="86" loading="{lazy}"{prio} decoding="async">\n'
            '            <span class="rank">{rank}</span>\n'
            '          </span>\n'
            '          <span class="info">\n'
            '            <span class="head"><span class="cat">{cat}</span><span class="rate">{rate}%</span><span class="stamp">{stamp}</span></span>\n'
            '            <span class="name">{name}</span>\n'
            '            <span class="note">{note}</span>\n'
            '            <span class="price-row">\n'
            '              <span class="was">{lp}원</span>\n'
            '              <span class="price">{sp}<small>원</small></span>\n'
            '              <span class="go">최저가 보기'
            ' <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"'
            ' stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h13M12 5l7 7-7 7"/></svg></span>\n'
            '            </span>\n'
            '          </span>\n'
            '        </a>\n'
            '      </article>\n'.format(
                url=html.escape(it["url"], quote=True),
                name=name,
                search=html.escape(search, quote=True),
                img=html.escape(it["image"], quote=True),
                lazy="eager" if first else "lazy",
                prio=' fetchpriority="high"' if first else "",
                rank=i,
                rate=rate,
                stamp=stamp_of(it),
                cat=html.escape(cat),
                note=html.escape(it["note"]),
                lp=fmt(lp),
                sp=fmt(sp),
            )
        )

    if errors:
        sys.exit("\n".join(["data.json 검사 실패:"] + errors))

    uniq = []
    for c in cats:
        if c not in uniq:
            uniq.append(c)
    chips = ['<button type="button" class="chip" data-cat="전체" aria-pressed="true">전체</button>']
    chips += ['<button type="button" class="chip" data-cat="{}" aria-pressed="false">{}</button>'.format(
        html.escape(c, quote=True), html.escape(c)) for c in uniq]

    dates = sorted(it.get("added", "") for it in items if it.get("added"))
    stamps = sorted(it.get("priceCheckedAt", "") for it in items if it.get("priceCheckedAt"))
    price_ref = stamps[-1] if stamps else ""
    updated = human_date(dates[-1]) if dates else human_date(date.today().isoformat())
    og_image = SITE_URL + items[0]["image"]

    with open(os.path.join(ROOT, "template.html"), encoding="utf-8") as f:
        tpl = f.read()

    out = (tpl
           .replace("{{TITLE}}", html.escape("csdeal185 | " + brand["title"]))
           .replace("{{LEDE}}", html.escape(brand["lede"]))
           .replace("{{DISCLOSURE}}", html.escape(brand["disclosure"]))
           .replace("{{INSTAGRAM}}", html.escape(brand["instagram"], quote=True))
           .replace("{{UPDATED}}", updated)
           .replace("{{PRICE_REF}}", stamp_of({"priceCheckedAt": price_ref}))
           .replace("{{COUNT}}", str(len(items)))
           .replace("{{OGIMAGE}}", html.escape(og_image, quote=True))
           .replace("{{SITE_URL}}", html.escape(SITE_URL, quote=True))
           .replace("{{CHIPS}}", "".join(chips))
           .replace("{{CARDS}}", "\n".join(cards)))

    header = ("<!doctype html>\n<!-- index.html 은 data.json 에서 자동 생성됩니다. "
              "수정은 data.json → python3 build.py -->\n")
    out = out.replace("<!doctype html>\n", header, 1)

    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
        f.write(out)

    print("index.html 생성 완료 — 상품 {}개, 기준일 {}".format(len(items), updated))


if __name__ == "__main__":
    main()
