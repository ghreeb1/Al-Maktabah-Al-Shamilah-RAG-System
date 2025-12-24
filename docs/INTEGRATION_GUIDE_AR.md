# تكامل ChromaDB و Hadith_db - دليل الدمج

## 📋 الملخص
تم دمج قاعدة البيانات الجديدة (Hadith_db) مع النظام الموجود بحيث يقدم النظام بحثاً شاملاً من مصدرين:
1. **ChromaDB** - المكتبة الشاملة الأساسية
2. **Hadith_db** - قاعدة الأحاديث الجديدة

---

## 🔧 التعديلات الرئيسية

### 1. **main.py** - التحديثات الأساسية

#### الـ Imports الجديدة:
```python
import numpy as np
from typing import List, Dict
from hadith_db import get_hadith_db, get_hadith_db_stats
```

#### تحميل قاعدة البيانات الحديثية:
```python
hadith_db = get_hadith_db()
if hadith_db.is_ready():
    print(f"✓ Hadith Database ready with {hadith_db.get_count()} entries")
else:
    print("⚠️ Hadith Database not ready, will proceed with ChromaDB only")
```

#### دالة البحث الموحدة: `search_combined()`
هذه الدالة تقوم بـ:
- البحث في ChromaDB والحصول على أفضل النتائج
- البحث في Hadith_db والحصول على أفضل النتائج
- دمج وترتيب النتائج حسب الصلة
- إرجاع نتائج موحدة

```python
def search_combined(query: str, top_k: int = 10) -> Dict:
    """Search both ChromaDB and Hadith_db for comprehensive results"""
    results = {
        "chroma_results": [],      # نتائج ChromaDB
        "hadith_results": [],      # نتائج Hadith_db
        "combined_results": [],    # النتائج المدمجة والمرتبة
        "total_from_chroma": 0,
        "total_from_hadith": 0
    }
```

---

### 2. **Endpoints المحدثة والجديدة**

#### `/api/search` - البحث الموحد
**التغيير:** بدلاً من البحث في ChromaDB فقط، يبحث الآن في المصدرين معاً

```json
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
  ]
}
```

#### `/api/chat_assistant` - المساعد الذكي
**التحديث:** يستخدم الآن البحث الموحد للسياق

الدالة تقوم بـ:
1. البحث في كلا المصدرين عن السياق
2. استخراج أفضل النتائج
3. إرسالها إلى Gemini مع السؤال

#### `/api/stats` - إحصائيات المصادر (جديد)
```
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

#### `/health` - الفحص الصحي
**التحديث:** يظهر الآن إحصائيات كلا المصدرين

```json
{
  "status": "healthy",
  "message": "ChromaDB: 15000 documents, Hadith_db: 50000 entries",
  "collection_count": 65000
}
```

---

## 📊 كيفية عمل البحث الموحد

```
┌─────────────────────────────────────────────┐
│         User Query (Arabic)                 │
└──────────────────────┬──────────────────────┘
                       │
            ┌──────────┴──────────┐
            │                     │
       ┌────▼─────┐         ┌────▼─────┐
       │ ChromaDB  │         │ Hadith_db │
       │  Search   │         │   Search  │
       └────┬─────┘         └────┬─────┘
            │                     │
            │ Query Embedding     │ Query Embedding
            │ (Cosine Sim)        │ (Cosine Sim)
            │                     │
       ┌────▼──────────────────────▼─────┐
       │   Combine & Sort Results        │
       │   by Similarity Score           │
       └────┬──────────────────────────────┘
            │
       ┌────▼─────────────────────────┐
       │  Generate Context (Top-K)    │
       └────┬──────────────────────────┘
            │
       ┌────▼──────────────────────┐
       │  Call LLM/Gemini          │
       │  with Combined Context    │
       └────┬──────────────────────┘
            │
       ┌────▼────────────────────┐
       │  Return Answer + Sources │
       └─────────────────────────┘
```

---

## 🎯 ميزات البحث الموحد

### 1. **البحث الشامل**
- يجمع نتائج من مصدرين مختلفين
- يعطي أولوية للنتائج الأكثر صلة
- يسيطر على التكرار

### 2. **الترتيب الذكي**
- نتائج Hadith_db مرتبة حسب درجة التشابه (similarity_score)
- نتائج ChromaDB لها درجة ثابتة (0.5)
- يتم دمجها وترتيبها معاً

### 3. **معالجة الأخطاء**
- إذا فشل أحد المصدرين، يستمر النظام بالمصدر الآخر
- لا يوقف النظام إذا كان أحد المصدرين غير متاح

### 4. **معلومات المصدر**
يتم حفظ معلومات مفصلة لكل نتيجة:
- اسم الكتاب/المجموعة
- الفصل (للأحاديث)
- معرف الحديث
- درجة التشابه

---

## 🚀 كيفية الاستخدام

### 1. **تشغيل الخادم**
```bash
cd backend
python -m uvicorn app.main:app --reload
```

### 2. **اختبار البحث الموحد**
```bash
# تشغيل الاختبار
python test_combined_search.py
```

### 3. **استخدام API**

#### مثال: البحث
```bash
curl -X POST "http://localhost:8000/api/search" \
  -H "Content-Type: application/json" \
  -d '{"query": "أحكام الصيام", "top_k": 10}'
```

#### مثال: المحادثة
```bash
curl -X POST "http://localhost:8000/api/chat_assistant" \
  -H "Content-Type: application/json" \
  -d '{"message": "ما أحكام الصلاة في الإسلام؟"}'
```

#### مثال: الإحصائيات
```bash
curl "http://localhost:8000/api/stats"
```

---

## 📁 الملفات المتعلقة

| الملف | الوصف |
|------|-------|
| `backend/app/main.py` | الملف الرئيسي - يحتوي على الـ endpoints والبحث الموحد |
| `backend/hadith_db.py` | مكتبة Hadith_db - تحميل وبحث الأحاديث |
| `backend/db.py` | مكتبة ChromaDB - الاتصال والبحث |
| `backend/utils.py` | دوال مساعدة - تنظيف النصوص |
| `backend/test_combined_search.py` | ملف الاختبار |
| `backend/Hadith_db/embeddings.npy` | قاعدة الـ embeddings |
| `backend/Hadith_db/metadata.json` | البيانات الوصفية |

---

## ⚙️ المتطلبات

```txt
fastapi==0.109.0
uvicorn[standard]==0.27.0
chromadb==0.4.22
sentence-transformers==2.3.1
numpy==1.26.3
python-dotenv==1.0.0
pydantic==2.5.3
```

جميع المتطلبات موجودة بالفعل في `requirements.txt`

---

## 🐛 معالجة الأخطاء الشائعة

### 1. **"Hadith Database not ready"**
- تأكد من أن الملفات موجودة في `backend/Hadith_db/`
- تحقق من أن `embeddings.npy` و `metadata.json` موجودة

### 2. **"Error searching Hadith_db"**
- تحقق من أن الـ embeddings صحيحة
- تأكد من توافق نسخة numpy

### 3. **الأداء بطيء**
- استخدم `top_k` أقل (مثل 5 بدلاً من 10)
- تأكد من أن `model.encode()` سريعة

---

## 📝 ملاحظات مهمة

1. **الـ Embeddings Model**: كلا المصدرين يستخدم نفس النموذج `intfloat/multilingual-e5-small`
2. **التطبيع**: يتم تطبيع الـ embeddings قبل حساب التشابه
3. **Threshold**: هناك حد أدنى للتشابه (0.3) في Hadith_db

---

## 🎓 الخطوات التالية (اختياري)

1. **تحسين الترتيب**: استخدام طرق ترتيب أكثر تطوراً (reranking)
2. **التصفية الذكية**: تصفية النتائج حسب الفئة أو النوع
3. **التخزين المؤقت**: إضافة caching للنتائج المتكررة
4. **الإحصائيات المفصلة**: تتبع جودة النتائج

---

## 📞 الدعم

للمزيد من التفاصيل، راجع:
- `backend/hadith_db.py` - توثيق فئة HadithDB
- `backend/db.py` - توثيق ChromaDB integration
- API documentation: `http://localhost:8000/docs`

