#!/usr/bin/env python3
"""Dựng ảnh phong cảnh trang chủ (Frontend V4) từ ảnh gốc đã duyệt.

Đầu vào: một file CSV (UTF-8) với các cột
  group,file,focal,author,license,source
  group   : id nhóm chủ đề trong landscapeGroups() của index.html
            (nature, climate, education, work, tech, travel, health, culture, community, default)
  file    : đường dẫn ảnh gốc (JPG/PNG/WebP), ngang, tối thiểu 1600px
  focal   : điểm lấy nét CSS object-position, ví dụ "50% 60%"
  author, license, source : tác giả, giấy phép (ví dụ "CC BY-SA 4.0"), link trang gốc

Đầu ra: assets/landscapes/<group>-<v>-960.webp và -1600.webp (16:9, cắt theo điểm lấy nét),
và in ra dòng `const LS_IMG={...};` để dán vào index.html.
Ngân sách: bản 960 <= 150 KB, bản 1600 <= 300 KB (tự hạ chất lượng nếu vượt).

Cách chạy: python3 tools/build_landscapes.py danh-sach.csv
"""
import csv
import hashlib
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "landscapes"
GROUPS = {"nature", "climate", "education", "work", "tech", "travel", "health", "culture", "community", "default"}
SIZES = ((960, 150_000), (1600, 300_000))


def crop_16_9(im: Image.Image, focal: str) -> Image.Image:
    fx, fy = (float(v.strip().rstrip("%")) / 100 for v in (focal or "50% 60%").split()[:2])
    w, h = im.size
    tw, th = w, round(w * 9 / 16)
    if th > h:
        th, tw = h, round(h * 16 / 9)
    x = min(max(round(fx * w - tw / 2), 0), w - tw)
    y = min(max(round(fy * h - th / 2), 0), h - th)
    return im.crop((x, y, x + tw, y + th))


def save_webp(im: Image.Image, path: Path, budget: int) -> int:
    for q in (80, 74, 68, 62, 56, 50):
        im.save(path, "WEBP", quality=q, method=6)
        if path.stat().st_size <= budget:
            break
    return path.stat().st_size


def main(csv_path: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    js = {}
    with open(csv_path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            g = row["group"].strip()
            if g not in GROUPS:
                sys.exit(f"Nhóm không hợp lệ: {g}")
            src = Path(row["file"]).expanduser()
            im = Image.open(src).convert("RGB")
            if im.width < 1600:
                print(f"Cảnh báo: {src.name} chỉ rộng {im.width}px", file=sys.stderr)
            v = hashlib.sha256(src.read_bytes()).hexdigest()[:8]
            im = crop_16_9(im, row.get("focal", ""))
            for w, budget in SIZES:
                out = OUT / f"{g}-{v}-{w}.webp"
                n = save_webp(im.resize((w, round(w * 9 / 16)), Image.LANCZOS), out, budget)
                print(f"{out.relative_to(ROOT)}  {n // 1024} KB")
            js[g] = {"img": 1, "v": v, "focal": "50% 50%", "author": row["author"].strip(),
                     "lic": row["license"].strip(), "src": row["source"].strip()}
    print("\nconst LS_IMG=" + json.dumps(js, ensure_ascii=False, separators=(",", ":")) + ";")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
