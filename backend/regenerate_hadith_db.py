#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script to regenerate Hadith_db with real Arabic text from CSV files
"""

import os
import json
import numpy as np
import pandas as pd
from pathlib import Path
from sentence_transformers import SentenceTransformer
from tqdm import tqdm

# Configuration
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Data Hadith")
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Hadith_db")
EMBEDDING_MODEL = "intfloat/multilingual-e5-small"

# Hadith collections
COLLECTIONS = ["Bukhari", "Muslim", "AbuDaud", "Tirmizi", "Nesai", "IbnMaja"]


def load_all_hadiths():
    """Load all hadiths from CSV files"""
    all_hadiths = []
    
    for collection in COLLECTIONS:
        collection_path = os.path.join(DATA_DIR, collection)
        if not os.path.exists(collection_path):
            print(f"⚠️ Collection not found: {collection}")
            continue
        
        csv_files = list(Path(collection_path).glob("*.csv"))
        print(f"\n📚 Processing {collection}: {len(csv_files)} files")
        
        for csv_file in csv_files:
            try:
                # Try reading with different encodings
                try:
                    df = pd.read_csv(csv_file, encoding='utf-8')
                except:
                    df = pd.read_csv(csv_file, encoding='latin-1')
                
                chapter_name = csv_file.stem  # e.g., "Chapter1"
                
                # Find the Arabic text column (usually contains Arabic characters)
                text_column = None
                for col in df.columns:
                    sample = str(df[col].iloc[0]) if len(df) > 0 else ""
                    # Check if column contains Arabic text
                    if any('\u0600' <= c <= '\u06FF' for c in sample):
                        if len(sample) > 50:  # Only consider columns with substantial text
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
                    
                    # Skip empty or very short texts
                    if len(text.strip()) < 20:
                        continue
                    
                    # Skip if it's just numbers or metadata
                    if text.replace('.', '').replace(' ', '').isdigit():
                        continue
                    
                    hadith_id = f"{collection}_{chapter_name}_{idx}"
                    
                    all_hadiths.append({
                        "id": hadith_id,
                        "collection": collection,
                        "chapter": chapter_name,
                        "hadith_number": str(idx + 1),
                        "text": text[:2000]  # Limit text length
                    })
                    
            except Exception as e:
                print(f"  ⚠️ Error reading {csv_file.name}: {e}")
                continue
    
    return all_hadiths


def generate_embeddings(hadiths, model):
    """Generate embeddings for all hadiths"""
    print(f"\n🔄 Generating embeddings for {len(hadiths)} hadiths...")
    
    texts = [h["text"] for h in hadiths]
    
    # Process in batches
    batch_size = 32
    all_embeddings = []
    
    for i in tqdm(range(0, len(texts), batch_size), desc="Generating embeddings"):
        batch = texts[i:i+batch_size]
        embeddings = model.encode(batch, show_progress_bar=False)
        all_embeddings.extend(embeddings)
    
    return np.array(all_embeddings)


def main():
    print("=" * 60)
    print("Hadith Database Regeneration")
    print("=" * 60)
    
    # Check data directory
    if not os.path.exists(DATA_DIR):
        print(f"✗ Data directory not found: {DATA_DIR}")
        return
    
    # Load embedding model
    print(f"\n🔧 Loading embedding model: {EMBEDDING_MODEL}...")
    model = SentenceTransformer(EMBEDDING_MODEL)
    print("✓ Model loaded")
    
    # Load all hadiths
    print("\n📖 Loading hadiths from CSV files...")
    hadiths = load_all_hadiths()
    print(f"✓ Loaded {len(hadiths)} hadiths")
    
    if len(hadiths) == 0:
        print("✗ No hadiths found!")
        return
    
    # Generate embeddings
    embeddings = generate_embeddings(hadiths, model)
    print(f"✓ Generated {len(embeddings)} embeddings")
    
    # Create output directory
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # Save embeddings
    embeddings_file = os.path.join(OUTPUT_DIR, "embeddings.npy")
    np.save(embeddings_file, embeddings)
    print(f"✓ Saved embeddings to {embeddings_file}")
    
    # Save metadata
    metadata_file = os.path.join(OUTPUT_DIR, "metadata.json")
    with open(metadata_file, 'w', encoding='utf-8') as f:
        json.dump({"data": hadiths}, f, ensure_ascii=False, indent=2)
    print(f"✓ Saved metadata to {metadata_file}")
    
    # Summary
    print("\n" + "=" * 60)
    print("Regeneration Complete!")
    print("=" * 60)
    print(f"Total hadiths: {len(hadiths)}")
    print(f"Embeddings shape: {embeddings.shape}")
    
    # Show sample
    print("\n📋 Sample hadith:")
    if hadiths:
        sample = hadiths[0]
        print(f"  ID: {sample['id']}")
        print(f"  Collection: {sample['collection']}")
        print(f"  Text preview: {sample['text'][:100]}...")


if __name__ == "__main__":
    main()
