# API Documentation - توثيق الـ API

## 📡 الخوادم والمنافذ

**البيئة التطويرية:**
```
http://localhost:8000
```

**Swagger UI (تفاعلي):**
```
http://localhost:8000/docs
```

**ReDoc (توثيق سهل):**
```
http://localhost:8000/redoc
```

---

## 🔍 Endpoints الرئيسية

### 1️⃣ البحث الموحد

#### `POST /api/search`

البحث الشامل من ChromaDB و Hadith_db معاً

**Request:**
```json
{
  "query": "أحكام الصلاة",
  "top_k": 10
}
```

**Parameters:**
- `query` (string, required): نص البحث بالعربية
- `top_k` (integer, optional): عدد النتائج (5-30، الافتراضي: 10)

**Response (200 OK):**
```json
{
  "answer": "الإجابة المولدة من الـ LLM...",
  "retrieved_chunks": [
    "النص الأول المسترجع...",
    "النص الثاني المسترجع..."
  ],
  "sources": [
    {
      "content": "محتوى النص",
      "book_name": "صحيح البخاري",
      "chunk_index": 0,
      "file_name": "Chapter1.csv",
      "original_text": "النص الأصلي"
    },
    {
      "content": "محتوى النص",
      "book_name": "سنن الترمذي",
      "chunk_index": 0,
      "file_name": "سنن الترمذي - الفصل 5",
      "original_text": "hadith_id_123"
    }
  ],
  "query": "أحكام الصلاة",
  "top_k": 10
}
```

**Response (400 Bad Request):**
```json
{
  "detail": "Query cannot be empty"
}
```

**Response (500 Internal Server Error):**
```json
{
  "detail": "Search error: ..."
}
```

**مثال cURL:**
```bash
curl -X POST "http://localhost:8000/api/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "أحكام الصيام",
    "top_k": 5
  }'
```

**مثال Python:**
```python
import requests

response = requests.post(
    "http://localhost:8000/api/search",
    json={
        "query": "أحكام الزكاة",
        "top_k": 10
    }
)

data = response.json()
print(f"الإجابة: {data['answer']}")
print(f"عدد المصادر: {len(data['sources'])}")
```

---

### 2️⃣ المحادثة الذكية

#### `POST /api/chat_assistant`

محادثة ذكية مع استخدام البحث الموحد للسياق

**Request:**
```json
{
  "message": "ما أحكام الصلاة في الإسلام؟",
  "history": []
}
```

**Parameters:**
- `message` (string, required): رسالة المستخدم
- `history` (array, optional): سجل المحادثة السابقة

**Response (200 OK):**
```json
{
  "response": "الإجابة الذكية من Gemini مع استخدام السياق من المكتبة..."
}
```

**مثال cURL:**
```bash
curl -X POST "http://localhost:8000/api/chat_assistant" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "حدثني عن فضائل الصلاة"
  }'
```

**مثال Python:**
```python
import requests

response = requests.post(
    "http://localhost:8000/api/chat_assistant",
    json={
        "message": "ما هي أركان الإسلام الخمسة؟"
    }
)

print(response.json()["response"])
```

---

### 3️⃣ الإحصائيات

#### `GET /api/stats`

عرض إحصائيات شاملة عن قواعد البيانات

**Request:**
```
GET /api/stats
```

**Response (200 OK):**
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

**مثال cURL:**
```bash
curl "http://localhost:8000/api/stats"
```

**مثال Python:**
```python
import requests

response = requests.get("http://localhost:8000/api/stats")
stats = response.json()

print(f"ChromaDB: {stats['chroma_db']['count']} وثيقة")
print(f"Hadith_db: {stats['hadith_db']['count']} حديث")
print(f"المجموع: {stats['total_documents']} مستند")
```

---

### 4️⃣ الفحص الصحي

#### `GET /health`

فحص صحة النظام والاتصالات

**Request:**
```
GET /health
```

**Response (200 OK - Healthy):**
```json
{
  "status": "healthy",
  "message": "ChromaDB: 15000 documents, Hadith_db: 50000 entries",
  "collection_count": 65000
}
```

**Response (200 OK - Degraded):**
```json
{
  "status": "degraded",
  "message": "ChromaDB: 0 documents, Hadith_db: 50000 entries",
  "collection_count": 50000
}
```

**Response (200 OK - Unhealthy):**
```json
{
  "status": "unhealthy",
  "message": "System error: ...",
  "collection_count": null
}
```

**مثال cURL:**
```bash
curl "http://localhost:8000/health"
```

---

### 5️⃣ تصدير الوثيقة

#### `POST /api/export/docx`

تصدير النتائج إلى ملف Word

**Request:**
```json
{
  "title": "عنوان البحث",
  "content": "محتوى البحث...",
  "sources": [...]
}
```

**Response (200 OK):**
- ملف Word قابل للتنزيل

---

## ⚙️ حالات الخطأ الشائعة

### 400 Bad Request
```json
{
  "detail": "Query cannot be empty"
}
```
**السبب:** الـ query فارغ أو لم يتم إرساله

### 500 Internal Server Error
```json
{
  "detail": "Search error: ..."
}
```
**السبب:** خطأ في البحث أو معالجة البيانات

### 404 Not Found
```json
{
  "detail": "API endpoint not found"
}
```
**السبب:** الـ endpoint غير موجود

---

## 📊 معدلات النجاح والأداء

### أوقات الاستجابة المتوقعة:

| العملية | الوقت المتوقع |
|--------|--------------|
| البحث البسيط | 0.5-1 ثانية |
| البحث الموحد | 1-2 ثانية |
| المحادثة الذكية | 2-5 ثواني |

### معدلات النجاح:

| الحالة | النسبة |
|-------|------|
| بحث ناجح | > 95% |
| محادثة ناجحة | > 90% |
| توفر المصادر | 100% |

---

## 🔐 الأمان والحدود

### حدود الطلبات:

- **Maximum Query Length**: 1000 حرف
- **Maximum top_k**: 30 نتيجة
- **Rate Limit**: بلا حد للتطوير

### Headers المهمة:

```
Content-Type: application/json
Accept-Language: ar
Accept-Encoding: gzip, deflate
```

---

## 🧪 أمثلة الاستخدام الكامل

### مثال 1: البحث والحصول على النتائج

```bash
#!/bin/bash

# البحث
RESPONSE=$(curl -s -X POST "http://localhost:8000/api/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "أحكام الصلاة",
    "top_k": 5
  }')

# استخراج الإجابة
ANSWER=$(echo $RESPONSE | grep -o '"answer":"[^"]*"' | head -1)

echo "الإجابة: $ANSWER"
```

### مثال 2: المحادثة المتسلسلة

```python
import requests
import json

API_URL = "http://localhost:8000"

def chat(message):
    response = requests.post(
        f"{API_URL}/api/chat_assistant",
        json={"message": message}
    )
    return response.json()["response"]

# محادثة
print("مساعد ذكي: مرحباً بك في المكتبة الشاملة")
while True:
    user_input = input("أنت: ")
    if user_input.lower() in ["exit", "quit"]:
        break
    
    response = chat(user_input)
    print(f"المساعد: {response}\n")
```

### مثال 3: البحث والتصدير

```python
import requests
from docx import Document

response = requests.post(
    "http://localhost:8000/api/search",
    json={"query": "سيرة النبي محمد", "top_k": 10}
)

data = response.json()

# إنشاء وثيقة
doc = Document()
doc.add_heading(data["query"], level=1)
doc.add_paragraph(data["answer"])

# حفظ
doc.save("result.docx")
print("تم حفظ النتيجة في result.docx")
```

---

## 📚 المراجع والموارد

- **OpenAPI/Swagger**: `/docs`
- **ReDoc**: `/redoc`
- **OpenAPI JSON**: `/openapi.json`

---

## 🔗 روابط مهمة

- Homepage: `http://localhost:8000/`
- API Docs: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- Health: `http://localhost:8000/health`
- Stats: `http://localhost:8000/api/stats`

---

## ✅ جدول الـ Status Codes

| الكود | المعنى | الوصف |
|------|-------|-------|
| 200 | OK | الطلب نجح بنجاح |
| 400 | Bad Request | الطلب غير صحيح |
| 404 | Not Found | الـ endpoint غير موجود |
| 500 | Server Error | خطأ في الخادم |

---

**آخر تحديث:** ديسمبر 2025
**الإصدار:** 1.0.0

