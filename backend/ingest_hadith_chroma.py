
import os
import sys
import pandas as pd
from pathlib import Path
from tqdm import tqdm
from dotenv import load_dotenv

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from db import get_chroma_client, get_collection, HADITH_COLLECTION_NAME
from utils import clean_arabic_text

# Load environment variables
load_dotenv()

# Configuration
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Data Hadith")
BATCH_SIZE = 100

# Hadith collections mapping
COLLECTIONS = ["Bukhari", "Muslim", "AbuDaud", "Tirmizi", "Nesai", "IbnMaja"]

def load_and_ingest_hadiths(collection_name, chroma_collection):
    """Load hadiths from CSV files for a specific collection and ingest into Chroma"""
    collection_path = os.path.join(DATA_DIR, collection_name)
    if not os.path.exists(collection_path):
        print(f"⚠️ Collection directory not found: {collection_path}")
        return 0

    csv_files = list(Path(collection_path).glob("*.csv"))
    print(f"\n📚 Processing {collection_name}: {len(csv_files)} files")

    total_added = 0
    documents = []
    metadatas = []
    ids = []

    for csv_file in csv_files:
        try:
            # Try reading with different encodings
            try:
                df = pd.read_csv(csv_file, encoding='utf-8')
            except:
                df = pd.read_csv(csv_file, encoding='latin-1')
            
            chapter_name = csv_file.stem

            # Find text column
            text_column = None
            for col in df.columns:
                sample = str(df[col].iloc[0]) if len(df) > 0 else ""
                if any('\u0600' <= c <= '\u06FF' for c in sample) and len(sample) > 50:
                    text_column = col
                    break
            
            if text_column is None:
                 # Fallback: use the longest text column
                max_len = 0
                for col in df.columns:
                    sample_len = df[col].astype(str).str.len().mean()
                    if sample_len > max_len:
                        max_len = sample_len
                        text_column = col

            if text_column is None:
                continue

            for idx, row in df.iterrows():
                text = str(row[text_column]) if pd.notna(row[text_column]) else ""
                
                if len(text.strip()) < 20:
                    continue
                
                # Clean text
                cleaned_text = clean_arabic_text(text)
                if not cleaned_text:
                    continue

                hadith_id = f"{collection_name}_{chapter_name}_{idx}"
                
                documents.append(cleaned_text)
                metadatas.append({
                    "book_name": collection_name,
                    "chapter": chapter_name,
                    "hadith_number": str(idx + 1),
                    "original_text": text[:1000], # Store original text
                    "type": "hadith",
                    "hadith_id": hadith_id
                })
                ids.append(hadith_id)

                if len(documents) >= BATCH_SIZE:
                    chroma_collection.add(
                        documents=documents,
                        metadatas=metadatas,
                        ids=ids
                    )
                    total_added += len(documents)
                    documents = []
                    metadatas = []
                    ids = []
        
        except Exception as e:
            print(f"  ⚠️ Error reading {csv_file.name}: {e}")
            continue

    # Add remaining
    if documents:
        chroma_collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
        total_added += len(documents)
    
    return total_added

def main():
    print("=" * 60)
    print("Hadith ChromaDB Ingestion")
    print("=" * 60)

    if not os.path.exists(DATA_DIR):
        print(f"✗ Data directory not found: {DATA_DIR}")
        return

    print("\n🔧 Initializing ChromaDB for Hadith...")
    client = get_chroma_client()
    
    # Create or get the dedicated hadith collection
    # We might want to clear it first to ensure fresh start
    try:
        client.delete_collection(HADITH_COLLECTION_NAME)
        print(f"✓ Deleted existing collection: {HADITH_COLLECTION_NAME}")
    except:
        pass

    collection = get_collection(client, name=HADITH_COLLECTION_NAME, create_if_not_exists=True)
    print(f"✓ Created collection: {HADITH_COLLECTION_NAME}")

    total_hadiths = 0
    for col_name in COLLECTIONS:
        count = load_and_ingest_hadiths(col_name, collection)
        print(f"  ✓ Added {count} hadiths from {col_name}")
        total_hadiths += count

    print("\n" + "=" * 60)
    print("Ingestion Complete!")
    print(f"Total Hadiths Ingested: {total_hadiths}")
    print("=" * 60)

if __name__ == "__main__":
    main()
