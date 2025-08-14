
# لوحة متابعة المنشورات – لمركز طبي

حل بسيط بدون Google Sheets لمتابعة منشورات حسابات السوشيال ميديا (Instagram Reels فقط، YouTube Shorts فقط، TikTok، و X). أنت تضيف بيانات الدخول/المفاتيح الرسمية، والنظام يسحب المنشورات تلقائيًا ويعرضها في لوحة مبسّطة مع فلاتر (اليوم، آخر 7 أيام، هذا الشهر).

> **مهم**: هذا المشروع يستخدم واجهات المنصات الرسمية. يجب الالتزام بسياسات كل منصة، والحصول على التصاريح (scopes) المناسبة.

## المزايا
- سحب تلقائي كل 15 دقيقة (يمكن تعديلها).
- تخزين محلي في SQLite.
- واجهة إعدادات لإضافة الحسابات وبيانات الاعتماد كـ JSON.
- عرض شبكة للمنشورات مع روابط مباشرة.
- زر "تحديث الآن" لجلب فوري.

## التشغيل المحلي

1) المتطلبات:
- Python 3.11+

2) تثبيت الحزم:
```bash
cd backend
python -m venv .venv
. .venv/bin/activate  # على ويندوز: .venv\Scripts\activate
pip install -r requirements.txt
```

3) نسخ ملف البيئة وتعبئته:
```bash
cp .env.example .env
# ثم افتح .env واملأ القيم
```

> يمكنك أيضًا إضافة الحسابات من واجهة **/settings** مباشرة بإدخال JSON للاعتمادات.

4) تشغيل الخادم:
```bash
uvicorn main:app --reload --port 8000
```
ثم افتح: http://localhost:8000

## تنسيق بيانات الاعتماد (JSON)

- **Instagram (Instagram Graph API)**  
  ```json
  {"access_token":"YOUR_LONG_LIVED_TOKEN","ig_user_id":"1784..."}
  ```
  يحصل الحساب التجاري/المنشئ على `ig_user_id` من Meta، ويجب أن يكون التوكن طويل العمر.

- **YouTube (YouTube Data API v3)**  
  ```json
  {"api_key":"AIza...","channel_id":"UC..."}
  ```

- **TikTok (Open API / Display API)**  
  ```json
  {"access_token":"YOUR_TIKTOK_TOKEN","base_url":"https://open-api.tiktok.com"}
  ```

- **X (Twitter) API v2**  
  ```json
  {"bearer_token":"YOUR_BEARER","user_id":"123456"}
  ```

> ⚠️ **أمان البيانات**: يتم حفظ بيانات الاعتماد بنص صريح لغرض التبسيط. في الإنتاج استخدم تشفيرًا وخزنة أسرار وقيّد الوصول للشبكة.

## تغيير وتيرة الجلب
افتح `backend/main.py` وعدّل سطر المجدول:
```python
scheduler.add_job(fetch_all, "interval", minutes=15, id="fetch_job", replace_existing=True)
```

## ملاحظات API
- **Instagram**: نستخدم `/{ig-user-id}/media?fields=id,caption,media_type,media_url,permalink,timestamp`.
- **YouTube**: نجلب Playlist الرفع من `channels.list` ثم عناصره عبر `playlistItems.list`.
- **TikTok**: مثال على `video/list/` (قد تحتاج صلاحيات `video.list`). 
- **X**: نستخدم `GET /2/users/:id/tweets` مع Bearer Token (حسب خطّة الوصول).

## تنبيهات
- هذه النسخة للعرض السريع. وسّعها بإشعارات بريد/تليجرام، تقارير PDF، أو تصنيفات لكل فرع.
- الالتزام دوماً بسياسات الخصوصية لكل منصة.


## التصفية الحالية
- Instagram: نطلب الحقل `media_product_type` ونحتفظ فقط بالوسائط التي قيمتها `REELS` (مع `media_type=VIDEO`).
- YouTube: نتحقق من `videos.list` ونحتفظ بالفيديوهات ذات المدة ≤ 60 ثانية ونعرض رابط `/shorts/`.
- TikTok: جميع الفيديوهات قصيرة بطبيعتها؛ لا حاجة لتصفية إضافية.


## تشغيل أونلاين (3 طرق سريعة)

> **مهم**: يفضل استخدام قاعدة بيانات Postgres مُدارة بدل SQLite حتى لا تفقد البيانات عند إعادة تشغيل الحاوية. اضبط المتغير `DATABASE_URL` مثلًا:
>
> `DATABASE_URL=postgresql+psycopg2://USER:PASSWORD@HOST:PORT/DBNAME`

### الطريقة A) Render.com (الأبسط)
1) اربط مستودع Git يحتوي هذا المشروع. (ارفع الملفات إلى GitHub مثلًا).  
2) على Render اختر **New > Web Service** ثم **Environment: Docker**.  
3) ارفع `render.yaml` أو اترك Render يبني من `backend/Dockerfile`.  
4) في **Environment Variables** أضف:
   - `APP_SECRET` أي قيمة قوية.
   - `DATABASE_URL` يفضل Postgres مدار (يمكن إنشاء Postgres من Render وإسناد المتغير تلقائيًا).
5) اضغط Deploy. بعد الإقلاع افتح رابط الخدمة: `/settings` لإضافة مفاتيح المنصات.

### الطريقة B) Railway (سهل وسريع)
1) أنشئ مشروعًا جديدًا وارفع الكود.  
2) Railway يقرأ `Procfile` تلقائيًا، أو أنشئ خدمة Docker باستخدام `backend/Dockerfile`.  
3) أضف متغيرات البيئة (`APP_SECRET` و`DATABASE_URL`).  
4) انشر الخدمة ثم افتح الدومين.

### الطريقة C) Google Cloud Run (مجرّبة ومحمية)
1) فعّل Cloud Run وArtifact Registry.  
2) من جذر المشروع شغّل:
```bash
gcloud builds submit --tag REGION-docker.pkg.dev/PROJECT_ID/social-monitor/app:latest
gcloud run deploy social-monitor   --image REGION-docker.pkg.dev/PROJECT_ID/social-monitor/app:latest   --region REGION --platform managed --allow-unauthenticated   --set-env-vars APP_SECRET=change-me,DATABASE_URL=sqlite:///./social_monitor.db
```
3) افتح الرابط الناتج وأدخل إلى `/settings` لإعداد الحسابات.

### الجلب التلقائي
الجدولة تعمل داخل التطبيق كل 15 دقيقة عبر APScheduler طالما الخدمة تعمل. لتأكيد الجلب حتى لو أوقفت المنصة الحاوية الخاملة، يمكنك إنشاء Job خارجي (Cron) يزور endpoint:
```
GET /fetch-now
```
مرة كل 10–15 دقيقة.
