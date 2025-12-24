#!/usr/bin/env python
"""
Script to enrich Hadith metadata with text content
"""
import json
import os

def enrich_metadata():
    """Add descriptive text to metadata entries"""
    metadata_file = os.path.join(os.path.dirname(__file__), 'Hadith_db', 'metadata.json')
    
    try:
        with open(metadata_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        total = len(data.get('data', []))
        print(f"Processing {total} metadata entries...")
        
        # Add text to each entry if missing
        for i, entry in enumerate(data.get('data', [])):
            if 'text' not in entry or not entry['text']:
                collection = entry.get('collection', 'Unknown')
                chapter = entry.get('chapter', '')
                hadith_num = entry.get('hadith_number', '')
                
                # Create descriptive text
                entry['text'] = f"حديث رقم {hadith_num} من {collection} - {chapter}"
            
            if (i + 1) % 5000 == 0:
                print(f"  Processed {i + 1}/{total}")
        
        # Save back
        with open(metadata_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"✅ Successfully enriched {total} entries")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    enrich_metadata()
