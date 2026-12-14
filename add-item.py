#!/usr/bin/env python3
"""새 상품을 data.json 맨 위에 추가하고 index.html 까지 다시 만든다.

예)
  python3 add-item.py --name "홈플래닛 무선 청소기" --category 생활가전 \
      --list 129000 --sale 69000 --url https://link.coupang.com/a/xxxx \
      --image ~/downloads/item.png --note "가볍고 흡입력 좋은 무선 청소기"

--image 는 로컬 파일 경로를 주면 assets/ 로 640x640 JPEG 복사하고,
이미 assets/ 안에 있는 파일명이면 그대로 쓴다.
"""
import argparse
import json
import os
import re
import subprocess
import sys
from datetime import date, datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.abspath(__file__))


def slugify(text, fallback):
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s[:40] or fallback


def prep_image(src, name):
    if src.startswith("assets/") and os.path.exists(os.path.join(ROOT, src)):
        return src
    if not os.path.exists(os.path.expanduser(src)):
        sys.exit("이미지 파일을 찾을 수 없습니다: " + src)
    from PIL import Image
    out_name = "item-" + date.today().isoformat() + "-" + slugify(name.split()[0], "deal") + ".jpg"
    dest = os.path.join(ROOT, "assets", out_name)
    im = Image.open(os.path.expanduser(src))
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGB", im.size, (255, 255, 255))
        bg.paste(im, mask=im.split()[-1])
        im = bg
    else:
        im = im.convert("RGB")
    if im.size != (640, 640):
        im = im.resize((640, 640), Image.LANCZOS)
    im.save(dest, "JPEG", quality=86, optimize=True, progressive=True)
    return "assets/" + out_name


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--name", required=True)
    p.add_argument("--note", required=True)
    p.add_argument("--list", required=True, type=int, dest="list_price")
    p.add_argument("--sale", required=True, type=int, dest="sale_price")
    p.add_argument("--url", required=True)
    p.add_argument("--image", required=True)
    p.add_argument("--category", default="추천템")
    p.add_argument("--id", default="")
    a = p.parse_args()

    if a.sale_price >= a.list_price:
        sys.exit("할인가가 정가보다 낮아야 합니다.")

    path = os.path.join(ROOT, "data.json")
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    image = prep_image(a.image, a.name)
    item_id = a.id or slugify(a.name, "deal") + "-" + date.today().isoformat()
    if any(it.get("id") == item_id for it in data["items"]):
        sys.exit("이미 같은 id 가 있습니다: " + item_id)

    data["items"].insert(0, {
        "id": item_id,
        "added": date.today().isoformat(),
        "priceCheckedAt": datetime.now(timezone(timedelta(hours=9))).replace(microsecond=0).isoformat(),
        "category": a.category,
        "name": a.name,
        "note": a.note,
        "listPrice": a.list_price,
        "salePrice": a.sale_price,
        "url": a.url,
        "image": image,
    })
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")

    subprocess.run([sys.executable, os.path.join(ROOT, "build.py")], check=True)
    print("추가 완료: {} ({} → {}원)".format(a.name, a.list_price, a.sale_price))


if __name__ == "__main__":
    main()
