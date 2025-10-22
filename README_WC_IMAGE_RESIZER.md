# המרת גודל תמונה חשבשבת גו נייצ׳ר מהאתרים

האפליקציה מקבלת CSV מייצוא WooCommerce (עמודות SKU ו-Images), בוחרת **תמונת מוצר ראשית אחת** לכל SKU,
ומייצרת קובץ תמונה בשם **ה-SKU בלבד** (לכן אין מספור/גודל בשם הקובץ). עבור כל גודל שבוחרים נוצר ZIP נפרד.

## Streamlit
```
pip install -r requirements_wc_image_resizer.txt
streamlit run wc_image_resizer_app.py
```
- בחר אתר מקור (GoNature/GoTactical) כדי להשלים נתיבים יחסיים אם קיימים.
- הזן גדלים (למשל: 1080,500,250).
- העלה CSV → התחל עיבוד → הורד ZIP לכל גודל. בתוך כל ZIP כל קובץ נקרא: <SKU>.jpg

## CLI
```
python wc_image_resizer_cli.py export.csv --sku-col SKU --images-col Images --sizes 1080,500,250 --out-dir ./out_images
```
