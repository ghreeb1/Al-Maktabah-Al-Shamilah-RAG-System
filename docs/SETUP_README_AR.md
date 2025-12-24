# نظام البحث الموحد - المكتبة الشاملة

## 🎯 نظرة عامة

نظام بحث متقدم يجمع بين قاعدتي بيانات:
- **ChromaDB**: المكتبة الشاملة الأساسية (النصوص الكاملة)
- **Hadith_db**: قاعدة الأحاديث الجديدة (الأحاديث النبوية)

---

## ⚙️ التثبيت والإعداد

### 1. المتطلبات
- Python 3.8+
- pip (مدير الحزم)

### 2. تثبيت المكتبات
```bash
cd backend
pip install -r requirements.txt
```

### 3. التحقق من البيانات
تأكد من وجود الملفات التالية:
```
backend/
├── Hadith_db/
│   ├── embeddings.npy
│   └── metadata.json
├── chroma_db/
│   ├── chroma.sqlite3
│   └── d930c746-d801-4798-9d74-0dd5b13dacce/
└── ...
```

---

## 🚀 تشغيل النظام

### الطريقة 1: تشغيل الخادم
```bash
cd backend
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

ثم افتح المتصفح على: `http://localhost:8000`

### الطريقة 2: تشغيل الاختبار
```bash
cd backend
python test_combined_search.py
```

### الطريقة 3: المثال البرمجي
```bash
cd backend
python example_combined_search.py
```

---

## 📡 API Endpoints

### 1. البحث الموحد
```http
POST /api/search
Content-Type: application/json

{
  "query": "أحكام الصلاة",
  "top_k": 10
}
```

**Response:**
```json
{
  "answer": "...",
  "retrieved_chunks": ["...", "..."],
  "sources": [
    {
      "content": "...",
      "book_name": "صحيح البخاري",
      "chunk_index": 0,
      "file_name": "...",
      "original_text": "..."
    }
  ],
  "query": "أحكام الصلاة",
  "top_k": 10
}
```

### 2. المساعد الذكي
```http
POST /api/chat_assistant
Content-Type: application/json

{
  "message": "ما أحكام الصلاة؟"
}
```

**Response:**
```json
{
  "response": "الإجابة الذكية..."
}
```

### 3. الإحصائيات
```http
GET /api/stats
```

**Response:**
```json
{
  "chroma_db": {
    "count": 15000
  },
  "hadith_db": {
    "count": 50000,
    "is_ready": true,
    "embedding_model": "intfloat/multilingual-e5-small",
    "embeddings_shape": [50000, 384]
  },
  "total_documents": 65000
}
```

### 4. الفحص الصحي
```http
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "message": "ChromaDB: 15000 documents, Hadith_db: 50000 entries",
  "collection_count": 65000
}
```

---

## 🔍 كيفية البحث

### البحث البسيط
```bash
curl -X POST "http://localhost:8000/api/search" \
  -H "Content-Type: application/json" \
  -d '{"query": "التفسير القرآني", "top_k": 5}'
```

### المحادثة
```bash
curl -X POST "http://localhost:8000/api/chat_assistant" \
  -H "Content-Type: application/json" \
  -d '{"message": "حدثني عن فضائل الصلاة"}'
```

---

## 📊 البنية المعمارية

```
┌─────────────────────────────────┐
│      User Interface (React)     │
└────────────────┬────────────────┘
                 │
┌────────────────▼────────────────┐
│      FastAPI Backend Server     │
├─────────────────────────────────┤
│ ├─ /api/search                  │
│ ├─ /api/chat_assistant          │
│ ├─ /api/stats                   │
│ └─ /health                      │
└────────┬──────────────────┬─────┘
         │                  │
    ┌────▼───┐         ┌────▼────────┐
    │ChromaDB│         │ Hadith_db   │
    │(Texts) │         │(Hadiths)    │
    └────────┘         └─────────────┘
         │                  │
    ┌────▼──────────────────▼────┐
    │ Sentence Transformers      │
    │ (Embeddings & Search)      │
    └────────────────────────────┘
         │
    ┌────▼────────────────────┐
    │ Gemini / LLM API        │
    │ (Answer Generation)     │
    └─────────────────────────┘
```

---

## 🎨 ميزات النظام

### 1. البحث الموحد
✅ يبحث في مصدرين معاً
✅ يجمع النتائج الأفضل
✅ يرتب حسب الصلة

### 2. المحادثة الذكية
✅ يفهم السياق
✅ يستخدم معلومات من كلا المصدرين
✅ يجيب بطريقة طبيعية

### 3. المرونة
✅ يعمل إذا فشل أحد المصدرين
✅ يدعم التعديل والتطوير
✅ معايير عالية للجودة

### 4. الأداء
✅ بحث سريع باستخدام embeddings
✅ تخزين مؤقت ذكي
✅ معالجة متوازية

---

## 🐛 حل المشاكل الشائعة

### مشكلة: "Hadith Database not ready"
**الحل:**
- تحقق من وجود `backend/Hadith_db/embeddings.npy`
- تحقق من وجود `backend/Hadith_db/metadata.json`
- تأكد من صحة المسارات

### مشكلة: "Connection refused"
**الحل:**
- تأكد من تشغيل الخادم
- تحقق من المنفذ (port) المستخدم (افتراضياً 8000)
- تأكد من عدم استخدام المنفذ من قبل برنامج آخر

### مشكلة: النتائج بطيئة
**الحل:**
- استخدم `top_k` أقل (مثل 5)
- تأكد من كفاية الموارد (RAM, CPU)
- استخدم Batch processing للبحث المتعدد

### مشكلة: عدم وجود نتائج
**الحل:**
- حاول باستخدام كلمات مختلفة
- تأكد من البيانات في قاعدة البيانات
- اختبر باستخدام `test_combined_search.py`

---

## 📈 التطوير والتخصيص

### إضافة مصدر جديد
يمكن إضافة مصادر جديدة بسهولة في `search_combined()`:

```python
# 3. Search New_Source
try:
    new_results = new_db.search(query_embedding[0], top_k=top_k)
    for result in new_results:
        results["new_results"].append({...})
except Exception as e:
    print(f"⚠️ Error: {e}")
```

### تحسين الترتيب
يمكن تحسين خوارزمية الترتيب في `get_score()`:

```python
def get_score(item):
    if item["type"] == "hadith":
        # زيادة وزن النتائج من Hadith_db
        return item.get("similarity_score", 0) * 1.5
    else:
        return item.get("position", 0) * 0.1
```

### التخزين المؤقت
يمكن إضافة caching:

```python
from functools import lru_cache

@lru_cache(maxsize=128)
def cached_search(query: str):
    return search_combined(query)
```

---

## 📚 المراجع والتوثيق

### الملفات الرئيسية
- `backend/app/main.py` - الـ endpoints والبحث
- `backend/hadith_db.py` - مكتبة الأحاديث
- `backend/db.py` - مكتبة ChromaDB
- `backend/utils.py` - الدوال المساعدة

### التوثيق الإضافي
- `INTEGRATION_GUIDE_AR.md` - دليل الدمج المفصل
- `test_combined_search.py` - اختبارات النظام
- `example_combined_search.py` - أمثلة الاستخدام

### Swagger/OpenAPI
يمكن رؤية جميع الـ endpoints على:
```
http://localhost:8000/docs
```

---

## 🤝 المساهمة والتطوير

نرحب بالملاحظات والتحسينات!

### خطوات المساهمة:
1. اختبر التغييرات محلياً
2. استخدم `test_combined_search.py` للتحقق
3. وثق التغييرات

---

## 📞 الدعم والمساعدة

للمزيد من المعلومات:
- اقرأ `INTEGRATION_GUIDE_AR.md`
- شغل `example_combined_search.py` للأمثلة
- تحقق من الأخطاء في console

---

## 📄 الترخيص

هذا المشروع مخصص لأغراض البحث والتطوير.

---

## 🎉 شكراً لاستخدام النظام!

نتمنى أن تجد النظام مفيداً. لا تتردد في الإبلاغ عن أي مشاكل أو اقتراح تحسينات.

