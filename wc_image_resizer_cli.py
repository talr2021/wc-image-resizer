# -*- coding: utf-8 -*-
import os, io, re, csv, argparse, zipfile
import pandas as pd
import requests
from PIL import Image, ImageOps

def to_square(img: Image.Image, size: int, bg=(255,255,255)) -> Image.Image:
    if img.mode in ("RGBA","P"):
        img = img.convert("RGB")
    img = ImageOps.contain(img, (size, size))
    canvas = Image.new("RGB", (size, size), bg)
    x = (size - img.width)//2; y = (size - img.height)//2
    canvas.paste(img, (x, y))
    return canvas

def fetch(url: str):
    try:
        h = {"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119 Safari/537.36"}
        r = requests.get(url, headers=h, timeout=25)
        r.raise_for_status()
        return r.content
    except Exception:
        return None

def normalize_urls(images_field: str) -> list[str]:
    urls = []
    if not images_field: return urls
    for raw in str(images_field).split(","):
        u = raw.strip().split("|")[0].strip()
        if u.startswith("http://") or u.startswith("https://"):
            urls.append(u)
    return urls

def clean_sku(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9\-_]+","", s or "SKU")

def main():
    ap = argparse.ArgumentParser(description="תמונה ראשית אחת לכל SKU ושם קובץ = SKU בלבד, בגדלים שתבחר.")
    ap.add_argument("csv_path", help="קובץ יצוא WooCommerce (CSV) עם עמודות SKU ו-Images")
    ap.add_argument("--sku-col", default="SKU", help="שם עמודת ה-SKU בקובץ")
    ap.add_argument("--images-col", default="Images", help="שם עמודת התמונות (URLs מופרדים בפסיקים)")
    ap.add_argument("--sizes", default="1080,500,250", help="גדלים מופרדים בפסיקים, למשל 1080,500")
    ap.add_argument("--out-dir", default="./out_images", help="תיקיית יצוא")
    args = ap.parse_args()

    sizes = [int(s.strip()) for s in args.sizes.split(",") if s.strip().isdigit()]
    os.makedirs(args.out_dir, exist_ok=True)

    df = pd.read_csv(args.csv_path, encoding="utf-8", dtype=str, keep_default_na=False)
    zips = {size: zipfile.ZipFile(os.path.join(args.out_dir, f"images_{size}.zip"), "w", zipfile.ZIP_DEFLATED) for size in sizes}

    for _, row in df.iterrows():
        raw_sku = (row.get(args.sku_col) or "").strip()
        sku = clean_sku(raw_sku)
        urls = normalize_urls(row.get(args.images_col, ""))
        chosen_url = None
        for url in urls:
            if url.startswith("http://") or url.startswith("https://"):
                chosen_url = url
                break
        if not chosen_url:
            continue
        content = fetch(chosen_url)
        if not content: 
            continue
        try:
            img = Image.open(io.BytesIO(content))
            for size in sizes:
                out = to_square(img, size, (255,255,255))
                ib = io.BytesIO()
                out.save(ib, format="JPEG", quality=90, optimize=True, progressive=True)
                zips[size].writestr(f"{sku}.jpg", ib.getvalue())
        except Exception:
            continue

    for z in zips.values():
        z.close()
    print("Done.")

if __name__ == "__main__":
    main()
