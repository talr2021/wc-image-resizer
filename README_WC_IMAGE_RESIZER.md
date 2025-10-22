# ממיר תמונות מייצוא WooCommerce (SKU Naming)

האפליקציה/כלי מקבל CSV ייצוא של WooCommerce (עמודות `SKU` ו-`Images`), מוריד את התמונות,
ומייצר קבצי JPG מרובעים (contain) בגדלים שתבחר (למשל 1080/500/250), בשם קובץ לפי ה-SKU והאינדקס.

## Streamlit
```
pip install -r requirements_wc_image_resizer.txt
streamlit run wc_image_resizer_app.py
```
- בחר אתר מקור (GoNature/GoTactical) כדי להשלים דומיין אם נתקלנו בנתיבים יחסיים.
- הזן גדלים (למשל `1080,500,250`).
- העלה CSV — בחר/י עמודות SKU ו-Images אם לא זוהו לבד — ולחץ/י "התחל עיבוד".
- תקבל/י כפתורי הורדה ל-ZIP לכל גודל + דו"ח עיבוד.

## CLI
```
python wc_image_resizer_cli.py export.csv --sku-col SKU --images-col Images --sizes 1080,500,250 --out-dir ./out_images
```
