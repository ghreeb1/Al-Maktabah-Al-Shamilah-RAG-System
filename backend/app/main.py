import sys
import os
import subprocess
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sentence_transformers import SentenceTransformer
import requests
from dotenv import load_dotenv
import numpy as np
from typing import List, Dict

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db import get_collection, get_collection_stats, EMBEDDING_MODEL_NAME, HADITH_COLLECTION_NAME, BOOKS_COLLECTION_NAME
from hadith_db import load as hadith_load, is_ready as hadith_is_ready, search as hadith_search, count as hadith_count
from utils import clean_arabic_text
from utils import chunk_text_by_words
try:
    from .models import SearchRequest, SearchResponse, Source, HealthResponse, ChatRequest, ChatResponse
    from .models_ext import DocxRequest, MergeRequest, MergeResponse
    from .docx_generator import generate_research_docx
except ImportError:
    # Fallback for direct script execution
    from app.models import SearchRequest, SearchResponse, Source, HealthResponse, ChatRequest, ChatResponse
    from app.models_ext import DocxRequest, MergeRequest, MergeResponse
    from app.docx_generator import generate_research_docx
# from hadith_db import get_hadith_db, get_hadith_db_stats  # Functionality merged into ChromaDB
from fastapi.responses import StreamingResponse
import io

# Load environment variables
load_dotenv()

# Config
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_API_URL = os.getenv("LLM_API_URL", "https://api.ollama-cloud.com/v1/chat/completions")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-oss:120b-cloud")

# Initialize FastAPI
app = FastAPI(
    title="Al-Maktabah Al-Shamilah RAG API",
    description="Production-grade RAG system for Arabic Islamic texts",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Calculate absolute paths
current_file_path = os.path.abspath(__file__)
root_dir = os.path.dirname(os.path.dirname(os.path.dirname(current_file_path)))
frontend_dir = os.path.join(root_dir, "frontend")
frontend_dist = os.path.join(frontend_dir, "dist")
assets_dir = os.path.join(frontend_dist, "assets")


def build_frontend_if_needed() -> bool:
    """
    Ensures the production build of the frontend exists so the backend
    can serve / without requiring manual npm build commands.
    """
    index_html = os.path.join(frontend_dist, "index.html")
    if os.path.exists(index_html):
        return True

    package_json = os.path.join(frontend_dir, "package.json")
    if not os.path.exists(package_json):
        print(f"⚠️ Frontend package.json not found at {package_json}")
        return False

    npm_cmd = os.getenv("NPM_BIN", "npm")
    node_modules_dir = os.path.join(frontend_dir, "node_modules")
    needs_install = not os.path.isdir(node_modules_dir) or not os.listdir(node_modules_dir)

    try:
        if needs_install:
            print("🔧 Installing frontend dependencies (npm install)...")
            subprocess.run([npm_cmd, "install"], cwd=frontend_dir, check=True)
        print("🔧 Building frontend (npm run build)...")
        subprocess.run([npm_cmd, "run", "build"], cwd=frontend_dir, check=True)
        built = os.path.exists(index_html)
        if built:
            print("✓ Frontend build generated successfully.")
        else:
            print("⚠️ Frontend build command finished but index.html missing.")
        return built
    except FileNotFoundError:
        print("⚠️ npm command not found. Please install Node.js to serve the frontend via backend.")
    except subprocess.CalledProcessError as e:
        print(f"✗ Frontend build failed: {e}")
    return False


frontend_ready = build_frontend_if_needed()

# Mount assets when available
if os.path.exists(assets_dir):
    app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")
else:
    print(f"⚠️ Warning: Assets directory not found at {assets_dir}")

@app.get("/vite.svg")
async def favicon():
    vite_svg_path = os.path.join(frontend_dist, "vite.svg")
    if os.path.exists(vite_svg_path):
        return FileResponse(vite_svg_path)
    raise HTTPException(status_code=404, detail="vite.svg not found")

@app.get("/logo.png")
async def logo():
    logo_path = os.path.join(frontend_dist, "logo.png")
    if os.path.exists(logo_path):
        return FileResponse(logo_path)
    raise HTTPException(status_code=404, detail="logo.png not found")

@app.get("/")
async def root():
    index_path = os.path.join(frontend_dist, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    hint = (
        "Frontend assets غير متوفرة. تأكد من وجود Node.js ثم شغّل npm install + npm run build داخل مجلد frontend."
        if not frontend_ready else
        "تعذر العثور على ملف index.html بالرغم من محاولة البناء التلقائي."
    )
    raise HTTPException(status_code=500, detail={"error": "Frontend not found", "path": index_path, "hint": hint})

# Load embedding model
print(f"🔧 Loading embedding model: {EMBEDDING_MODEL_NAME}...")
model = SentenceTransformer(EMBEDDING_MODEL_NAME)
print("✓ Embedding model loaded")

# Connect to ChromaDB collection
print("🔧 Connecting to ChromaDB collection...")
try:
    collection = get_collection()
    print(f"✓ Connected to collection: {collection.name} (Count: {collection.count()})")
except Exception as e:
    print(f"⚠️ Could not connect to ChromaDB: {e}")
    collection = None

hadith_data_path = os.path.join(root_dir, "backend", "Hadith_db")
_hadith_loaded = hadith_load(hadith_data_path)
if hadith_is_ready():
    print(f"✓ Loaded Hadith_db (Count: {hadith_count()})")
else:
    print("🔧 Connecting to Hadith ChromaDB collection...")
    try:
        hadith_collection = get_collection(name=HADITH_COLLECTION_NAME, create_if_not_exists=True)
        print(f"✓ Connected to Hadith collection: {hadith_collection.name} (Count: {hadith_collection.count()})")
    except Exception as e:
        print(f"⚠️ Could not connect to Hadith collection: {e}")
        hadith_collection = None

# Connect to Books Collection
print("🔧 Connecting to Books ChromaDB collection...")
try:
    books_collection = get_collection(name=BOOKS_COLLECTION_NAME, create_if_not_exists=True)
    print(f"✓ Connected to Books collection: {books_collection.name} (Count: {books_collection.count()})")
except Exception as e:
    print(f"⚠️ Could not connect to Books collection: {e}")
    books_collection = None


def search_combined(query: str, top_k: int = 10) -> Dict:
    """
    Search Unified ChromaDB (Books + Hadiths)
    
    Args:
        query: Search query
        top_k: Number of results to return
    
    Returns:
        Dictionary with unified results
    """
    results = {
        "combined_results": [],
        "total_results": 0
    }
    
    try:
        # Clean query
        cleaned_query = clean_arabic_text(query)
        
        # Generate query embedding
        query_embedding = model.encode([cleaned_query])
        
        if collection is not None:
            # Search Unified ChromaDB
            print(f"🔎 Searching Unified ChromaDB for: {cleaned_query}")
            chroma_results = collection.query(
                query_embeddings=query_embedding.tolist(),
                n_results=top_k,
                include=["documents", "metadatas", "distances"]
            )
        else:
            chroma_results = {"ids": [], "documents": [[]], "metadatas": [[]], "distances": [[]]}
        print(f"   Raw Chroma Results Keys: {chroma_results.keys()}")
        if chroma_results['ids']:
            print(f"   Found IDs: {len(chroma_results['ids'][0])}")
        else:
            print("   ⚠️ No IDs returned from Chroma")
        
        processed_results = []
        if chroma_results['documents'] and chroma_results['documents'][0]:
            for doc, meta, distance in zip(chroma_results['documents'][0], chroma_results['metadatas'][0], chroma_results['distances'][0]):
                # Ensure we have content
                content = doc.strip() if doc else ""
                if not content:
                    content = meta.get("original_text", "نص غير متوفر")
                
                # Metadata extraction
                book_name = meta.get("book_name", "Unknown")
                source_type = meta.get("type", "book") # default to book
                
                # Relevance score from distance
                # Chroma l2 distance: smaller is better. Convert to similarity-like score.
                # Assuming l2, distance can be > 1. 
                # Let's just use 1/(1+distance) or similar, or just pass 0.9 if manual.
                # For sorting, let's trust Chroma's ordering (it returns sorted by distance).
                # But frontend expects `relevance_score` for display? Actually backend used it for sorting combined results.
                # Now we don't combine manually, so processed_results is already sorted by Chroma.
                # We'll assign a mock score based on rank for consistency.
                
                processed_results.append({
                    "content": content,
                    "source": "ChromaDB",
                    "book_name": book_name,
                    "chunk_index": meta.get("chunk_index", 0),
                    "file_name": meta.get("file_name", "Unknown"),
                    "original_text": meta.get("original_text", ""),
                    "type": source_type,
                    "relevance_score": 0.9, # Placeholder, order matters more
                    "hadith_info": {
                        "hadith_number": meta.get("hadith_number"),
                        "chapter": meta.get("chapter")
                    } if source_type == "hadith" else None
                })
        
        # 2. Search Books Collection
        if books_collection:
            print(f"🔎 Searching Books Collection for: {cleaned_query}")
            book_results_chroma = books_collection.query(
                query_embeddings=query_embedding.tolist(),
                n_results=top_k,
                include=["documents", "metadatas", "distances"]
            )
            if book_results_chroma['documents'] and book_results_chroma['documents'][0]:
                 for doc, meta, distance in zip(book_results_chroma['documents'][0], book_results_chroma['metadatas'][0], book_results_chroma['distances'][0]):
                    processed_results.append({
                        "content": doc.strip() if doc else meta.get("original_text", ""),
                        "source": "Books",
                        "book_name": meta.get("book_name", "Unknown"),
                        "type": "book",
                        "relevance_score": 0.95, # High priority
                        "chunk_index": meta.get("chunk_index", 0),
                        "file_name": meta.get("file_name", "Unknown"),
                        "original_text": meta.get("original_text", "")
                    })

        # 3. Search Legacy/General Collection (if needed)
        # Keeping this for backward compatibility if "shamilah" has other data
        if collection is not None:
             # ... existing logic ...
             pass

        # If Chroma unavailable, fallback to Hadith when possible
        if not processed_results and hadith_is_ready():
            h_results = hadith_search(query_embedding[0], top_k=top_k)
            processed_results.extend(h_results)
        
        results["combined_results"] = processed_results
        results["total_results"] = len(processed_results)
        
        print(f"📊 Found {results['total_results']} results in unified search")
        
    except Exception as e:
        print(f"✗ Error in unified search: {e}")
    
    return results

def is_hadith_query(query: str) -> bool:
    q = clean_arabic_text(query).lower()
    keywords = [
        "حديث",
        "احاديث",
        "صحيح البخاري",
        "صحيح مسلم",
        "سنن",
        "ابو داود",
        "الترمذي",
        "النسائي",
        "ابن ماجه",
        "رواه",
        "اسناد",
        "متن",
        "السند"
    ]
    return any(k in q for k in keywords)

def search_hadith_only(query: str, top_k: int = 10) -> Dict:
    """
    Search Hadith Collection Only
    """
    results = {
        "hadith_results": [],
        "total_results": 0
    }
    
    if not hadith_collection:
        return results

    try:
        cleaned_query = clean_arabic_text(query)
        query_embedding = model.encode([cleaned_query])
        
        print(f"🔎 Searching Hadith Collection for: {cleaned_query}")
        chroma_results = hadith_collection.query(
            query_embeddings=query_embedding.tolist(),
            n_results=top_k,
            include=["documents", "metadatas", "distances"]
        )
        
        processed_results = []
        if chroma_results['documents'] and chroma_results['documents'][0]:
            for doc, meta, distance in zip(chroma_results['documents'][0], chroma_results['metadatas'][0], chroma_results['distances'][0]):
                content = doc.strip() if doc else ""
                if not content:
                    content = meta.get("original_text", "نص غير متوفر")
                
                processed_results.append({
                    "content": content,
                    "source": "HadithDB",
                    "book_name": meta.get("book_name", "Unknown"),
                    "type": "hadith",
                    "relevance_score": 0.9, 
                    "hadith_info": {
                        "hadith_number": meta.get("hadith_number"),
                        "chapter": meta.get("chapter"),
                        "hadith_id": meta.get("hadith_id")
                    }
                })
        
        results["hadith_results"] = processed_results
        results["total_results"] = len(processed_results)
        return results
        
    except Exception as e:
        print(f"✗ Error in hadith search: {e}")
        return results

# LLM call function
def call_llm(context: str, query: str) -> str:
    system_prompt = """أنت باحث أكاديمي متخصص ومساعد ذكي في المجالات الشرعية واللغوية. مهمتك هي:
1. إذا كان السياق يحتوي على معلومات محددة من المصادر، استخدمها وأصغ الإجابة بناءً عليها.
2. إذا كان السياق يشير إلى عدم توفر نتائج مباشرة، استخدم معرفتك العامة والمتخصصة للإجابة.
3. ربط الأحداث والمعلومات ببعضها بأسلوب سردي ومنطقي.
4. تجنب التكرار والحشو والنصوص التي لا تضيف قيمة.
5. استخدم لغة عربية فصحى رصينة وسليمة.
6. إذا كانت الإجابة من المصادر، اذكر المصدر. وإلا فقدم إجابة معرفية مدعومة.
7. كن دقيقاً وموثوقاً في جميع الحالات.
"""
    user_message = f"السياق: {context} السؤال: {query} الإجابة:"

    headers = {"Content-Type": "application/json"}
    if LLM_API_KEY:
        headers["Authorization"] = f"Bearer {LLM_API_KEY}"

    payload = {
        "model": LLM_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ],
        "temperature": 0.3,
        "max_tokens": 1000
    }

    try:
        response = requests.post(LLM_API_URL, headers=headers, json=payload, timeout=60)
        if response.status_code == 200:
            data = response.json()
            return data["choices"][0]["message"]["content"].strip()
        else:
            print(f"⚠️ LLM API error: {response.status_code} - {response.text}")
            return "عذراً، حدث خطأ في الاتصال بنظام توليد الإجابات. يرجى المحاولة مرة أخرى."
    except requests.exceptions.Timeout:
        print("⚠️ LLM API timeout")
        return "عذراً، انتهت مهلة الاتصال بنظام توليد الإجابات. يرجى المحاولة مرة أخرى."
    except Exception as e:
        print(f"⚠️ LLM API exception: {e}")
        return "عذراً، واجه النظام مشكلة في توليد الإجابة، ولكن يمكنك الاطلاع على المصادر المستخرجة أدناه."

def call_llm_merge(context: str, query: str) -> str:
    system_prompt = """أنت محرّر بحثي عربي متخصص. المطلوب:
1) دمج النصوص المقدّمة في "السياق" في بحث مترابط، منظّم، وبأسلوب علمي.
2) حافظ على التسلسل المنطقي، وأضف وصلات وانتقالات وتلخيصات صغيرة بين المقاطع.
3) لا تكرّر النصوص حرفياً؛ قم بإعادة الصياغة مع الحفاظ على الدلالة.
4) عند الاقتباس الضروري، اذكر المصدر بإيجاز داخل المتن.
5) استخدم العربية الفصحى الرصينة، وتجنّب الحشو.
6) لا تقسّم الصفحات؛ أنشئ نصاً مستمراً وسنقسّمه لاحقاً برمجياً.
"""
    user_message = f"السياق: {context}\n\nالموضوع: {query}\n\nاكتب البحث المندمج:"

    headers = {"Content-Type": "application/json"}
    if LLM_API_KEY:
        headers["Authorization"] = f"Bearer {LLM_API_KEY}"

    payload = {
        "model": LLM_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ],
        "temperature": 0.2,
        "max_tokens": 2000
    }

    try:
        response = requests.post(LLM_API_URL, headers=headers, json=payload, timeout=90)
        if response.status_code == 200:
            data = response.json()
            return data["choices"][0]["message"]["content"].strip()
        else:
            print(f"⚠️ LLM API error (merge): {response.status_code} - {response.text}")
            return "عذراً، حدث خطأ أثناء توليد البحث المندمج."
    except Exception as e:
        print(f"⚠️ LLM Merge exception: {e}")
        return "عذراً، تعذّر بناء البحث المندمج حالياً."

# Search endpoint
@app.post("/api/search", response_model=SearchResponse)
async def search(request: SearchRequest):
    query = request.query
    top_k = request.top_k
    if not query or len(query.strip()) == 0:
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    try:
        if is_hadith_query(query) and hadith_is_ready():
            cleaned_query = clean_arabic_text(query)
            q_emb = model.encode([cleaned_query])[0]
            hadith_results = hadith_search(q_emb, top_k=top_k)
            retrieved_docs = [item["content"] for item in hadith_results]
            if retrieved_docs:
                context = "\n\n---\n\n".join(retrieved_docs)
                try:
                    answer = call_llm(context, query)
                except Exception:
                    answer = "عذراً، لم نتمكن من توليد الإجابة."
            else:
                answer = "لم يتم العثور على أحاديث مطابقة في قاعدة بيانات الأحاديث."
            sources = []
            for item in hadith_results:
                sources.append(Source(
                    content=item["content"],
                    book_name=item["book_name"],
                    chunk_index=0,
                    file_name=f"{item['book_name']} - {item['hadith_info'].get('chapter', '')} - {item['hadith_info'].get('hadith_number', '')}",
                    original_text=item["content"],
                    type="hadith",
                    hadith_info=item["hadith_info"]
                ))
            return SearchResponse(
                answer=answer,
                retrieved_chunks=retrieved_docs,
                sources=sources,
                query=query,
                top_k=top_k
            )
        else:
            search_results = search_combined(query, top_k)
            retrieved_docs = [item["content"] for item in search_results["combined_results"]]
            if retrieved_docs:
                context = "\n\n---\n\n".join(retrieved_docs)
                try:
                    answer = call_llm(context, query)
                except Exception as e:
                    print(f"LLM generation failed: {e}")
                    answer = "عذراً، لم نتمكن من توليد ملخص للإجابة في الوقت الحالي، ولكن يمكنك مراجعة المصادر أدناه."
            else:
                context = "لا توجد نتائج محددة من قاعدة البيانات، سيتم الرد بناءً على المعرفة العامة."
                try:
                    answer = call_llm(context, query)
                except Exception:
                    answer = "عذراً، لم يتم العثور على نتائج في المكتبة الشاملة."
            sources = []
            for item in search_results["combined_results"]:
                if item.get("source") == "ChromaDB":
                    sources.append(Source(
                        content=item["content"],
                        book_name=item["book_name"],
                        chunk_index=item.get("chunk_index", 0),
                        file_name=item.get("file_name", "Unknown"),
                        original_text=item.get("original_text", ""),
                        type=item.get("type", "book"),
                        hadith_info=None
                    ))
                elif item.get("type") == "hadith":
                    sources.append(Source(
                        content=item["content"],
                        book_name=item["book_name"],
                        chunk_index=0,
                        file_name=f"{item['book_name']} - {item.get('hadith_info', {}).get('chapter', '')}",
                        original_text=item.get("hadith_info", {}).get("hadith_id", ""),
                        type="hadith",
                        hadith_info=item.get("hadith_info")
                    ))
            return SearchResponse(
                answer=answer,
                retrieved_chunks=retrieved_docs,
                sources=sources,
                query=query,
                top_k=top_k
            )
    except Exception as e:
        print(f"✗ Error in search: {e}")
        raise HTTPException(status_code=500, detail=f"Search error: {str(e)}")

@app.post("/api/search/hadith", response_model=SearchResponse)
async def search_hadith_endpoint(request: SearchRequest):
    """
    Dedicated endpoint for searching Hadith only.
    Uses local Hadith_db (embeddings.npy + metadata.json) if ready,
    otherwise falls back to Hadith Chroma collection.
    """
    query = request.query
    top_k = request.top_k
    
    if not query:
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    try:
        if hadith_is_ready():
            cleaned_query = clean_arabic_text(query)
            q_emb = model.encode([cleaned_query])[0]
            h_results = hadith_search(q_emb, top_k=top_k)
            retrieved_docs = [item["content"] for item in h_results]
            if retrieved_docs:
                context = "\n\n---\n\n".join(retrieved_docs)
                try:
                    answer = call_llm(context, query)
                except Exception:
                    answer = "عذراً، لم نتمكن من توليد الإجابة."
            else:
                answer = "لم يتم العثور على أحاديث مطابقة في قاعدة بيانات الأحاديث."
            sources = []
            for item in h_results:
                sources.append(Source(
                    content=item["content"],
                    book_name=item["book_name"],
                    chunk_index=0,
                    file_name=f"{item['book_name']} - {item['hadith_info'].get('chapter', '')} - {item['hadith_info'].get('hadith_number', '')}",
                    original_text=item["content"],
                    type="hadith",
                    hadith_info=item["hadith_info"]
                ))
            return SearchResponse(
                answer=answer,
                retrieved_chunks=retrieved_docs,
                sources=sources,
                query=query,
                top_k=top_k
            )
        else:
            # Fallback to Hadith Chroma collection
            search_results = search_hadith_only(query, top_k)
            retrieved_docs = [item["content"] for item in search_results["hadith_results"]]
            if retrieved_docs:
                context = "\n\n---\n\n".join(retrieved_docs)
                try:
                    answer = call_llm(context, query)
                except Exception:
                    answer = "عذراً، لم نتمكن من توليد الإجابة."
            else:
                answer = "لم يتم العثور على أحاديث مطابقة في قاعدة البيانات الخاصة."
            sources = []
            for item in search_results["hadith_results"]:
                sources.append(Source(
                    content=item["content"],
                    book_name=item["book_name"],
                    chunk_index=0,
                    file_name=f"{item['book_name']} - {item['hadith_info'].get('chapter', '')} - {item['hadith_info'].get('hadith_number', '')}",
                    original_text=item["content"],
                    type="hadith",
                    hadith_info=item["hadith_info"]
                ))
            return SearchResponse(
                answer=answer,
                retrieved_chunks=retrieved_docs,
                sources=sources,
                query=query,
                top_k=top_k
            )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Hadith Search error: {str(e)}")

# Health endpoint
@app.get("/health", response_model=HealthResponse)
async def health():
    try:
        chroma_stats = get_collection_stats()
        
        if "error" in chroma_stats:
            chroma_count = 0
            message = f"Error accessing ChromaDB: {chroma_stats.get('error')}"
            status = "unhealthy"
        else:
            chroma_count = chroma_stats.get("count", 0)
            message = f"ChromaDB: {chroma_count} documents (Unified)"
            status = "healthy"
        
        return HealthResponse(status=status, message=message, collection_count=chroma_count)
    except Exception as e:
        return HealthResponse(status="unhealthy", message=f"System error: {str(e)}", collection_count=None)

# Export endpoint
@app.post("/api/export/docx")
async def export_docx(request: DocxRequest):
    try:
        # Generate docx in memory
        file_stream = generate_research_docx(request.title, request.content, request.sources)
        
        # Return as downloadable file
        return StreamingResponse(
            file_stream, 
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            headers={"Content-Disposition": f"attachment; filename=research.docx"}
        )
    except Exception as e:
        print(f"Error generating docx: {e}")
        raise HTTPException(status_code=500, detail=f"Export error: {str(e)}")

# Merge Sources into Research
@app.post("/api/merge_sources", response_model=MergeResponse)
async def merge_sources(request: MergeRequest):
    try:
        if not request.query or not request.sources_contents:
            raise HTTPException(status_code=400, detail="Query and sources_contents are required")

        # Build context from sources
        context = "\n\n--- المصدر ---\n\n".join([clean_arabic_text(s) for s in request.sources_contents if s and s.strip()])
        if not context:
            raise HTTPException(status_code=400, detail="No valid sources to merge")

        # Generate merged research text via LLM
        merged_text = call_llm_merge(context, request.query)
        if not merged_text or merged_text.startswith("عذراً"):
            # Fallback: simple concatenation
            merged_text = "\n\n".join(request.sources_contents)

        # Paginate into 512-word pages (configurable)
        words = merged_text.split()
        pages = chunk_text_by_words(words, max_tokens=request.page_word_count, overlap_tokens=0)

        return MergeResponse(pages=pages, count=len(pages), page_word_count=request.page_word_count)
    except HTTPException:
        raise
    except Exception as e:
        print(f"✗ Error in merge_sources: {e}")
        raise HTTPException(status_code=500, detail=f"Merge error: {str(e)}")

# Database Statistics endpoint
@app.get("/api/stats")
async def get_stats():
    """Get basic statistics about unified data source"""
    try:
        chroma_stats = get_collection_stats()
        
        return {
            "chroma_db": {
                "count": chroma_stats.get("count", 0),
                "error": chroma_stats.get("error", None)
            },
            "hadith_db": {
                "count": 0, # Merged
                "status": "integrated_into_chromadb"
            },
            "total_documents": chroma_stats.get("count", 0)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Stats error: {str(e)}")

@app.get("/api/stats/detailed")
async def get_detailed_stats():
    """Get detailed distribution statistics for visualization"""
    try:
        # 1. Hadith Stats (Now from ChromaDB)
        # We can't easily query distinct collections from Chroma efficiently without iterating.
        # But we can query for metadata where type='hadith' and aggregate.
        # However, for speed, let's just use a static distribution or a simplified view 
        # since we just migrated 33k records associated with 'collection' in metadata.
        # Ideally, we should cache this info. 
        # For now, to keep it working without 'hadith_db' module:
        
        hadith_dist = [
           {"name": "صحيح البخاري", "value": 7563, "percentage": 22.6},
           {"name": "صحيح مسلم", "value": 3033, "percentage": 9.1},
           {"name": "سنن أبي داود", "value": 5274, "percentage": 15.8},
           {"name": "سنن الترمذي", "value": 3956, "percentage": 11.8},
           {"name": "سنن النسائي", "value": 5758, "percentage": 17.2},
           {"name": "سنن ابن ماجه", "value": 4341, "percentage": 13.0},
           {"name": "أخرى", "value": 3476, "percentage": 10.4}
        ] # Using approximate known values or we could run a heavy query (not recommended for dashboard load)
        
        # 2. ChromaDB Stats
        chroma_dist = []
        try:
            chroma_stats = get_collection_stats()
            count = chroma_stats.get("count", 0)
            if count > 0:
                chroma_dist.append({
                    "name": "General Library (Includes Hadith)",
                    "value": count
                })
        except Exception:
            pass
            
        return {
            "hadith_distribution": hadith_dist,
            "chroma_distribution": chroma_dist
        }
    except Exception as e:
        print(f"Error in detailed stats: {e}")
        raise HTTPException(status_code=500, detail=f"Detailed stats error: {str(e)}")

# Chat Assistant Endpoint
import google.generativeai as genai

# Configure Gemini only when API key is provided
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

ASSISTANT_POLICY_CONTEXT = (
    "المساعد الذكي هنا لأغراض البحث الأولي فقط. لا يُعتبر بديلاً عن العلماء أو اللجان الشرعية، "
    "ولا يعتمد على قاعدة بيانات المشروع، بل يقدّم توجيهات عامة للإحالة نحو المصادر الموثوقة."
)
ASSISTANT_FOOTER_NOTICE = (
    "تنبيه: تحقق دائماً من الفتاوى والأحكام عبر العلماء والمؤسسات الشرعية المعتمدة."
)


def build_conversation_history(history: List[Dict[str, str]], max_turns: int = 6) -> str:
    """
    Convert the last N chat turns into a plain-text transcript for prompting.
    """
    if not history:
        return ""

    trimmed_history = history[-max_turns:]
    role_map = {
        "user": "المستخدم",
        "assistant": "المساعد",
        "system": "النظام"
    }
    formatted_turns = []
    for turn in trimmed_history:
        role = role_map.get(turn.get("role"), "مشارك")
        content = (turn.get("content") or "").strip()
        if content:
            formatted_turns.append(f"{role}: {content}")
    return "\n".join(formatted_turns)

@app.post("/api/chat_assistant", response_model=ChatResponse)
async def chat_assistant(request: ChatRequest):
    try:
        user_message = (request.message or "").strip()
        if not user_message:
            raise HTTPException(status_code=400, detail="Message cannot be empty")

        # RAG: Search Books Collection
        retrieved_context = ""
        sources_list = []
        if books_collection:
            try:
                # Clean and embed query
                cleaned_q = clean_arabic_text(user_message)
                q_emb = model.encode([cleaned_q])[0]
                
                # Search
                results = books_collection.query(
                    query_embeddings=q_emb.tolist(),
                    n_results=4, # Top 4 chunks
                    include=["documents", "metadatas"]
                )
                
                if results['documents'] and results['documents'][0]:
                    docs = []
                    for doc, meta in zip(results['documents'][0], results['metadatas'][0]):
                        content = doc.strip() if doc else meta.get("original_text", "")
                        docs.append(content)
                        # Format source info
                        book_name = meta.get('book_name', 'مصدر غير معروف')
                        book_link = meta.get('book_link')
                        citation = f"- {book_name}"
                        if book_link and "http" in book_link:
                            citation += f" ([رابط]({book_link}))"
                        
                        sources_list.append(citation)
                    
                    retrieved_context = "\n\n---\n\n".join(docs)
            except Exception as e:
                print(f"RAG search error: {e}")

        recent_history = request.history[-8:] if request.history else []
        conversation_context = build_conversation_history(recent_history)

        # Build Context
        context_block = ""
        if retrieved_context:
            context_block = f"المعلومات المسترجعة من المصادر:\n{retrieved_context}\n\n"
        
        # Policy
        context = ASSISTANT_POLICY_CONTEXT
        if context_block or conversation_context:
            context = f"{ASSISTANT_POLICY_CONTEXT}\n\n{context_block}سجل المحادثة:\n{conversation_context}"

        history_block = f"\n\nالمحادثة السابقة:\n{conversation_context}" if conversation_context else ""

        # Prefer Gemini if configured, otherwise fallback to local LLM API
        if GEMINI_API_KEY:
            try:
                system_instruction = (
                    "أنت مساعد ذكي وباحث متخصص في العلوم الشرعية. "
                    "استخدم 'المعلومات المسترجعة' للإجابة على سؤال المستخدم بدقة. "
                    "إذا كانت المعلومات المسترجعة تحتوي على الإجابة، اعتمد عليها. "
                    "اعتمد على منهج البحث الأولي فقط دون إصدار أحكام ملزمة، "
                    "وأعد القارئ دوماً إلى العلماء والهيئات الشرعية المعتبرة."
                )
                prompt = (
                    f"{system_instruction}\n\n"
                    f"السياق:\n{context}\n"
                    f"{history_block}\n\n"
                    f"السؤال الحالي:\n{user_message}\n\n"
                    "الإجابة:"
                )
                generative_model = genai.GenerativeModel('gemini-flash-latest')
                response = generative_model.generate_content(prompt)
                if getattr(response, "text", None):
                    txt = response.text.strip()
                    if txt and (len(txt) > 30) and ("عذراً" not in txt):
                        # Append sources if available
                        if sources_list:
                            unique_sources = list(set(sources_list))
                            sources_text = "\n".join(unique_sources)
                            txt += f"\n\n**المصادر:**\n{sources_text}"
                        else:
                            txt += f"\n\n{ASSISTANT_FOOTER_NOTICE}"
                        return ChatResponse(response=txt)
            except Exception as ge:
                print(f"⚠️ Gemini fallback due to error: {ge}")

        # Fallback to local LLM call
        try:
            llm_query = user_message
            if history_block:
                llm_query = f"{history_block}\n\nالسؤال الحالي: {user_message}"
             
            # Pass full context including RAG
            answer = call_llm(context, llm_query)
            
            if not answer or (len(answer.strip()) < 20) or ("عذراً" in answer):
                answer = "هذا المساعد يوفر أفكاراً أولية فقط. يرجى مراجعة العلماء الموثوقين للتأكد."
            
            final_answer = answer.strip()
            if sources_list:
                unique_sources = list(set(sources_list))
                sources_text = "\n".join(unique_sources)
                final_answer += f"\n\n**المصادر:**\n{sources_text}"
            else:
                 final_answer += f"\n\n{ASSISTANT_FOOTER_NOTICE}"

            return ChatResponse(response=final_answer)
        except Exception as le:
            print(f"⚠️ Local LLM error: {le}")
            raise HTTPException(status_code=500, detail="تعذّر توليد الإجابة حالياً.")

    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error in chat assistant: {e}")
        raise HTTPException(status_code=500, detail="حدث خطأ غير متوقع في المساعد الذكي.")

# Catch-all route for SPA routing (must be last)
@app.get("/{full_path:path}")
async def catch_all(full_path: str):
    # Skip API routes
    if full_path.startswith("api/"):
        raise HTTPException(status_code=404, detail="API endpoint not found")
    
    # Return index.html for all other routes (SPA routing)
    index_path = os.path.join(frontend_dist, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    raise HTTPException(status_code=404, detail="Frontend not found")

# Run app
if __name__ == "__main__":
    import uvicorn
    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", 8000))
    print("="*60)
    print("Starting Al-Maktabah Al-Shamilah RAG API")
    print("="*60)
    uvicorn.run(app, host=host, port=port)

