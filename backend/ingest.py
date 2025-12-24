"""
Data ingestion script for Al-Maktabah Al-Shamilah Arabic dataset.

This script:
1. Reads all Arrow IPC Stream files from the data directory
2. Cleans Arabic text (removes diacritics, normalizes)
3. Chunks text semantically (max 512 tokens, 50 token overlap)
4. Generates embeddings using multilingual-e5-small
5. Stores in ChromaDB with metadata

Usage:
    python ingest.py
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

from db import get_chroma_client, get_collection, COLLECTION_NAME
from utils import clean_arabic_text, chunk_text

# Load environment variables
load_dotenv()

# Configuration
DATA_DIR = os.getenv("DATA_DIR", "D:/المكتبة الشاملة/data")
BATCH_SIZE = 100  # Process documents in batches


def read_arrow_file(file_path: str) -> List[Dict]:
    """
    Read an Arrow IPC Stream file and extract records.
    
    Args:
        file_path: Path to the Arrow file
        
    Returns:
        List of records as dictionaries
    """
    records = []
    
    try:
        with open(file_path, 'rb') as f:
            with pa.ipc.open_stream(f) as reader:
                # Read all batches
                for batch in reader:
                    # Convert to pandas for easier handling
                    df = batch.to_pandas()
                    records.extend(df.to_dict('records'))
        
        print(f"✓ Read {len(records)} records from {os.path.basename(file_path)}")
        return records
        
    except Exception as e:
        print(f"✗ Error reading {file_path}: {e}")
        return []


def extract_text_from_record(record: Dict) -> str:
    """
    Extract text content from a record.
    
    Different Arrow files may have different schemas.
    Common fields: 'text', 'content', 'body', 'matn'
    
    Args:
        record: Dictionary record from Arrow file
        
    Returns:
        Extracted text content
    """
    # Try common field names
    for field in ['text', 'content', 'body', 'matn', 'nass']:
        if field in record and record[field]:
            return str(record[field])
    
    # If no standard field found, concatenate all string values
    text_parts = []
    for key, value in record.items():
        if isinstance(value, str) and len(value) > 10:  # Skip short metadata fields
            text_parts.append(value)
    
    return ' '.join(text_parts)


def get_book_name_from_record(record: Dict) -> str:
    """
    Extract book name from record metadata.
    
    Args:
        record: Dictionary record
        
    Returns:
        Book name
    """
    for field in ['book', 'book_name', 'title', 'kitab']:
        if field in record and record[field]:
            return str(record[field])
    
    return "Unknown"


def process_file(file_path: str, collection, file_index: int) -> int:
    """
    Process a single Arrow file and add chunks to ChromaDB.
    
    Args:
        file_path: Path to Arrow file
        collection: ChromaDB collection
        file_index: Index of this file
        
    Returns:
        Number of chunks added
    """
    file_name = os.path.basename(file_path)
    print(f"\n📄 Processing file {file_index}: {file_name}")
    
    # Read records
    records = read_arrow_file(file_path)
    if not records:
        return 0
    
    total_chunks = 0
    documents = []
    metadatas = []
    ids = []
    
    # Process each record
    for record_idx, record in enumerate(tqdm(records, desc=f"Processing records")):
        # Extract text
        text = extract_text_from_record(record)
        if not text or len(text.strip()) < 50:  # Skip very short texts
            continue
        
        # Clean text
        cleaned_text = clean_arabic_text(text)
        if not cleaned_text:
            continue
        
        # Get book name
        book_name = get_book_name_from_record(record)
        
        # Chunk text
        chunks = chunk_text(cleaned_text, max_tokens=512, overlap_tokens=50)
        
        # Prepare batch data
        for chunk_idx, chunk in enumerate(chunks):
            # Create unique ID
            chunk_id = f"file_{file_index}_record_{record_idx}_chunk_{chunk_idx}"
            
            # Add to batch
            documents.append(chunk)
            metadatas.append({
                "book_name": book_name,
                "chunk_index": chunk_idx,
                "file_name": file_name,
                "original_text": text[:500],  # Store first 500 chars of original
                "record_index": record_idx
            })
            ids.append(chunk_id)
            
            total_chunks += 1
            
            # Add batch to collection
            if len(documents) >= BATCH_SIZE:
                try:
                    collection.add(
                        documents=documents,
                        metadatas=metadatas,
                        ids=ids
                    )
                    print(f"  ✓ Added batch of {len(documents)} chunks")
                    documents = []
                    metadatas = []
                    ids = []
                except Exception as e:
                    print(f"  ✗ Error adding batch: {e}")
                    documents = []
                    metadatas = []
                    ids = []
    
    # Add remaining documents
    if documents:
        try:
            collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )
            print(f"  ✓ Added final batch of {len(documents)} chunks")
        except Exception as e:
            print(f"  ✗ Error adding final batch: {e}")
    
    print(f"✓ Total chunks from {file_name}: {total_chunks}")
    return total_chunks


def main():
    """
    Main ingestion function.
    """
    print("=" * 60)
    print("Al-Maktabah Al-Shamilah Data Ingestion")
    print("=" * 60)
    
    # Check data directory
    if not os.path.exists(DATA_DIR):
        print(f"✗ Error: Data directory not found: {DATA_DIR}")
        print("Please update DATA_DIR in .env file")
        return
    
    # Find all Arrow files
    arrow_files = list(Path(DATA_DIR).glob("*.arrow"))
    if not arrow_files:
        print(f"✗ Error: No .arrow files found in {DATA_DIR}")
        return
    
    print(f"\n📁 Found {len(arrow_files)} Arrow files")
    
    # Initialize ChromaDB
    print("\n🔧 Initializing ChromaDB...")
    client = get_chroma_client()
    
    # Check if collection exists and ask for confirmation
    try:
        existing_collection = get_collection(client, create_if_not_exists=False)
        existing_count = existing_collection.count()
        print(f"\n⚠️  Collection '{COLLECTION_NAME}' already exists with {existing_count} documents")
        response = input("Do you want to delete and recreate it? (yes/no): ")
        if response.lower() == 'yes':
            client.delete_collection(COLLECTION_NAME)
            print("✓ Deleted existing collection")
        else:
            print("Exiting without changes")
            return
    except:
        print(f"✓ Creating new collection: {COLLECTION_NAME}")
    
    # Get or create collection
    collection = get_collection(client, create_if_not_exists=True)
    
    # Process all files
    total_chunks = 0
    for idx, file_path in enumerate(arrow_files, 1):
        chunks_added = process_file(str(file_path), collection, idx)
        total_chunks += chunks_added
    
    # Final statistics
    print("\n" + "=" * 60)
    print("Ingestion Complete!")
    print("=" * 60)
    print(f"Total files processed: {len(arrow_files)}")
    print(f"Total chunks added: {total_chunks}")
    print(f"Collection: {COLLECTION_NAME}")
    
    # Verify
    final_count = collection.count()
    print(f"Final collection count: {final_count}")
    
    if final_count != total_chunks:
        print(f"⚠️  Warning: Count mismatch (expected {total_chunks}, got {final_count})")


if __name__ == "__main__":
    main()
