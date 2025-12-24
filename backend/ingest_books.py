"""
Data ingestion script for Al-Maktabah Al-Shamilah Books dataset.

This script:
1. Reads the specific Arrow file: backend/books/shamela_books_info-train.arrow
2. Cleans Arabic text
3. Chunks text semantically
4. Generates embeddings
5. Stores in ChromeDB
"""

import pyarrow as pa
import os
import sys
from pathlib import Path
from typing import List, Dict
from tqdm import tqdm
from dotenv import load_dotenv

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from db import get_chroma_client, get_collection, BOOKS_COLLECTION_NAME
from utils import clean_arabic_text, chunk_text

# Load environment variables
load_dotenv()

# Configuration
BOOKS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "books")
TARGET_FILE = "shamela_books_info-train.arrow"
BATCH_SIZE = 50  # Smaller batch size for safety

def read_specific_arrow_file(file_path: str) -> List[Dict]:
    """Read the specific arrow file."""
    records = []
    try:
        if not os.path.exists(file_path):
             print(f"✗ File not found: {file_path}")
             return []

        # Try opening as stream first, then file if that fails (Arrow can be either)
        try:
            with pa.ipc.open_stream(file_path) as reader:
                for batch in reader:
                    df = batch.to_pandas()
                    records.extend(df.to_dict('records'))
        except Exception:
            # Try as file format
            with pa.ipc.open_file(file_path) as reader:
                # Read all batches
                for i in range(reader.num_record_batches):
                    batch = reader.get_batch(i)
                    df = batch.to_pandas()
                    records.extend(df.to_dict('records'))
        
        print(f"[OK] Read {len(records)} records from {os.path.basename(file_path)}")
        return records
        
    except Exception as e:
        print(f"[ERROR] Error reading {file_path}: {e}")
        return []

def extract_content(record: Dict) -> str:
    """Extract content from record. Since this is an info file, construct a description."""
    # Build a rich representation of the book metadata
    title = record.get('book_title') or "Unknown Title"
    author = record.get('author_name') or "Unknown Author"
    category = record.get('category') or "General"
    
    # We construct a 'document' that contains the metadata so it can be searched
    content = f"كتاب: {title}\nالمؤلف: {author}\nالتصنيف: {category}"
    return content

def process_books(file_path: str, collection):
    print(f"\n[INFO] Processing: {file_path}")
    records = read_specific_arrow_file(file_path)
    
    total_new_chunks = 0
    documents = []
    metadatas = []
    ids = []
    
    for record_idx, record in enumerate(tqdm(records, desc="Processing Books")):
        # Extract fields
        # Note: Adjust these keys based on actual schema if needed. 
        # Assuming general keys for now.
        # Extract fields based on discovered schema
        book_title = record.get('book_title') or "Unknown Book"
        category = record.get('category') or "General"
        # Handle encoding errors or nulls in author name
        author = record.get('author_name')
        if not author:
             author = "Unknown Author"
        
        book_link = record.get('book_link') or ""
        
        text = extract_content(record)
        
        if not text or len(text.strip()) < 50:
            continue
            
        cleaned_text = clean_arabic_text(text)
        if not cleaned_text:
            continue
            
        # Chunking
        chunks = chunk_text(cleaned_text, max_tokens=512, overlap_tokens=50)
        
        for chunk_idx, chunk in enumerate(chunks):
            chunk_id = f"book_{record_idx}_chunk_{chunk_idx}"
            
            documents.append(chunk)
            metadatas.append({
                "book_name": book_title,
                "type": "book",
                "author": author,
                "category": category,
                "book_link": book_link,
                "chunk_index": chunk_idx,
                "file_name": TARGET_FILE,
                "original_text": text[:500] # snippet
            })
            ids.append(chunk_id)
            total_new_chunks += 1
            
            if len(documents) >= BATCH_SIZE:
                 try:
                    collection.add(
                        documents=documents,
                        metadatas=metadatas,
                        ids=ids
                    )
                    documents = []
                    metadatas = []
                    ids = []
                 except Exception as e:
                    print(f"Error adding batch: {e}")
                    # reset to avoid stuck loop
                    documents = []
                    metadatas = []
                    ids = []

    # Final batch
    if documents:
        try:
            collection.add(documents=documents, metadatas=metadatas, ids=ids)
        except Exception as e:
            print(f"Error adding final batch: {e}")
            
    return total_new_chunks

def main():
    print("="*50)
    print("Ingesting Specific Books File")
    print("="*50)
    
    file_path = os.path.join(BOOKS_DIR, TARGET_FILE)
    if not os.path.exists(file_path):
        print(f"Target file not found at: {file_path}")
        return

    client = get_chroma_client()
    try:
        client.delete_collection(BOOKS_COLLECTION_NAME)
        print(f"✓ Deleted existing collection: {BOOKS_COLLECTION_NAME}")
    except:
        pass
    
    collection = get_collection(client, name=BOOKS_COLLECTION_NAME, create_if_not_exists=True)
    
    print(f"Target Collection: {collection.name}")
    print(f"Current Count: {collection.count()}")
    
    added = process_books(file_path, collection)
    
    print(f"\nDone. Added {added} chunks.")
    print(f"New Count: {collection.count()}")

if __name__ == "__main__":
    main()
