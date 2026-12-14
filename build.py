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
SITE_URL = "https://edpm1284-alt.github.io/csdeal185/"
WEEKDAY = ["월", "화", "수", "목", "금", "토", "일"]
ALLOWED_URL_PREFIX = ("https://link.coupang.com/", "https://www.coupang.com/", "https://coupa.ng/")


def warn(msg):
    print("  ! " + msg, file=sys.stderr)


def fmt(n):
    return "{:,}".format(int(n))


def human_date(iso):
    y, m, d = (int(x) for x in iso.split("-"))
    return "{}월 {}일({})".format(m, d, WEEKDAY[date(y, m, d).weekday()])


def main():
    with open(os.path.join(ROOT, "data.json"), encoding="utf-8") as f:
        data = json.load(f)

    brand = data["brand"]
    items = data["items"]
    if not items:
        sys.exit("data.json 의 items 가 비어 있습니다.")

    cards = []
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
        first = i == 1
        cards.append(
            '    <article class="card">\n'
            '      <a class="thumb" href="{url}" target="_blank" rel="sponsored noopener noreferrer" aria-label="{name}">\n'
            '        <img src="{img}" alt="{name}" width="640" height="640" loading="{lazy}"{prio} decoding="async">\n'
            '        <span class="rank">{rank:02d}</span>\n'
            '        <span class="rate-pill">{rate}%</span>\n'
            '      </a>\n'
            '      <div class="body">\n'
            '        <span class="cat">{cat}</span>\n'
            '        <h3 class="name">{name}</h3>\n'
            '        <p class="note">{note}</p>\n'
            '        <div class="prices">\n'
            '          <span class="was">{lp}원</span>\n'
            '          <span class="rate">{rate}%</span>\n'
            '          <span class="price">{sp}<small>원</small></span>\n'
            '        </div>\n'
            '        <a class="cta" href="{url}" target="_blank" rel="sponsored noopener noreferrer">\n'
            '          쿠팡에서 최저가 보기\n'
            '          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4"'
            ' stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h13M12 5l7 7-7 7"/></svg>\n'
            '        </a>\n'
            '      </div>\n'
            '    </article>\n'.format(
                url=html.escape(it["url"], quote=True),
                name=name,
                img=html.escape(it["image"], quote=True),
                lazy="eager" if first else "lazy",
                prio=' fetchpriority="high"' if first else "",
                rank=i,
                rate=rate,
                cat=html.escape(it.get("category", "추천템")),
                note=html.escape(it["note"]),
                lp=fmt(lp),
                sp=fmt(sp),
            )
        )

    if errors:
        sys.exit("\n".join(["data.json 검사 실패:"] + errors))

    dates = sorted(it.get("added", "") for it in items if it.get("added"))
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
           .replace("{{COUNT}}", str(len(items)))
           .replace("{{OGIMAGE}}", html.escape(og_image, quote=True))
           .replace("{{SITE_URL}}", html.escape(SITE_URL, quote=True))
           .replace("{{CARDS}}", "\n".join(cards)))

    header = ("<!doctype html>\n<!-- index.html 은 data.json 에서 자동 생성됩니다. "
              "수정은 data.json → python3 build.py -->\n")
    out = out.replace("<!doctype html>\n", header, 1)

    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
        f.write(out)

    print("index.html 생성 완료 — 상품 {}개, 기준일 {}".format(len(items), updated))


if __name__ == "__main__":
    main()
