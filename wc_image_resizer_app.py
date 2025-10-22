# -*- coding: utf-8 -*-
import os, io, re, csv, zipfile
from urllib.parse import urljoin
import streamlit as st
import pandas as pd
import requests
from PIL import Image, ImageOps

def to_square(img: Image.Image, size: int, bg=(255,255,255)) -> Image.Image:
    if img.mode in ("RGBA","P"):
        img = img.convert("RGB")
    img = ImageOps.contain(img, (size, size))
    canvas = Image.new("RGB", (size, size), bg)
    x = (size - img.width)//2
    y = (size - img.height)//2
    canvas.paste(img, (x, y))
    return canvas

def normalize_urls(images_field: str, base_domain: str) -> list[str]:
    urls = []
    if not images_field:
        return urls
    for raw in str(images_field).split(","):
        u = raw.strip()
        if not u: 
            continue
        u = u.split("|")[0].strip()
        if u.startswith("http://") or u.startswith("https://"):
            urls.append(u)
        elif u.startswith("/"):
            urls.append(urljoin(base_domain, u))
    return urls

def fetch(url: str) -> bytes | None:
    try:
        h = {"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119 Safari/537.36"}
        r = requests.get(url, headers=h, timeout=25)
        r.raise_for_status()
        return r.content
    except Exception:
        return None

def clean_sku(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9\-_]+","", s or "SKU")

st.set_page_config(page_title="המרת גודל תמונה חשבשבת גו נייצ׳ר מהאתרים", layout="wide")
st.title("המרת גודל תמונה חשבשבת גו נייצ׳ר מהאתרים")

with st.sidebar:
    site = st.radio("בחר אתר מקור", options=["GoNature", "GoTactical"], index=0, horizontal=False)
    domain = "https://gonature.co.il" if site == "GoNature" else "https://gotactical.co.il"
    sizes_str = st.text_input("גדלים (פיקסלים), מופרדים בפסיקים", value="1080,500,250")
    st.caption("הכלי בוחר תמונת מוצר ראשית אחת לכל SKU, ממיר לריבוע, ושומר בשם הקובץ = ה־SKU בלבד.")
    st.markdown(f"**דומיין בסיס:** {domain}")

uploaded = st.file_uploader("העלה קובץ יצוא WooCommerce (CSV)", type=["csv"])

if uploaded:
    df = pd.read_csv(uploaded, encoding="utf-8", dtype=str, keep_default_na=False)
    st.write("נמצאו", len(df), "שורות.")
    possible_sku = [c for c in df.columns if c.lower() in ("sku","מקט","מק\"ט","מק״ט")]
    possible_images = [c for c in df.columns if c.lower() in ("images","תמונות","image","product image")]
    col_sku = possible_sku[0] if possible_sku else st.selectbox("בחר עמודת SKU", options=df.columns)
    col_images = possible_images[0] if possible_images else st.selectbox("בחר עמודת תמונות (Images)", options=df.columns)
    sizes = [int(s.strip()) for s in sizes_str.split(",") if s.strip().isdigit()]
    go = st.button("התחל עיבוד")
    if go:
        if not sizes:
            st.error("לא הוגדרו גדלים תקינים.")
        else:
            report = []
            bundles = {size: io.BytesIO() for size in sizes}
            zips = {}
            for size, buf in bundles.items():
                zips[size] = zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED)
            total = len(df)
            prog = st.progress(0.0)
            for i, row in df.iterrows():
                raw_sku = (row.get(col_sku) or "").strip()
                sku = clean_sku(raw_sku)
                images_field = (row.get(col_images) or "").strip()
                urls = normalize_urls(images_field, base_domain=domain)
                chosen_url = None
                for url in urls:
                    if url.startswith("http://") or url.startswith("https://"):
                        chosen_url = url
                        break
                processed = False
                if chosen_url:
                    content = fetch(chosen_url)
                    if content:
                        try:
                            img = Image.open(io.BytesIO(content))
                            for size in sizes:
                                out = to_square(img, size, bg=(255,255,255))
                                ib = io.BytesIO()
                                out.save(ib, format="JPEG", quality=90, optimize=True, progressive=True)
                                zips[size].writestr(f"{sku}.jpg", ib.getvalue())
                            processed = True
                        except Exception:
                            processed = False
                report.append({"SKU": raw_sku, "Chosen image URL": chosen_url or "", "Processed": "Yes" if processed else "No"})
                prog.progress((i+1)/total)
            for z in zips.values():
                z.close()
            st.success("העיבוד הושלם.")
            for size, buf in bundles.items():
                buf.seek(0)
                st.download_button(label=f"הורד ZIP לגודל {size}×{size}", data=buf, file_name=f"images_{site}_{size}.zip")
            st.subheader("דוח עיבוד")
            st.dataframe(pd.DataFrame(report))
else:
    st.info("בחר אתר, הזן גדלים והעלה קובץ CSV. לכל SKU תיבחר תמונת מוצר אחת ושם הקובץ יהיה ה־SKU בלבד.")
