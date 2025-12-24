import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))
from backend.db import get_collection, BOOKS_COLLECTION_NAME

def verify():
    print("Verifying Ingestion...")
    try:
        collection = get_collection(name=BOOKS_COLLECTION_NAME, create_if_not_exists=False)
        print(f"Connected to {collection.name}")
        
        # Check specifically for books
        # Note: metadata filter might need adjustment if 'type' wasn't set correctly or if db logic differs
        results = collection.get(where={"type": "book"}, limit=5)
        
        count = len(results['ids'])
        print(f"Found {count} book chunks in sample")
        
        if count > 0:
            print("\nSample Metadata:")
            for meta in results['metadatas']:
                print(f"- {meta.get('book_name')} | {meta.get('file_name')}")
                
            print("\n[OK] Ingestion verified mostly successful.")
        else:
            print("\n[WARN] No chunks found with type='book'. Checking generic count...")
            print(f"Total count: {collection.count()}")
            
    except Exception as e:
        print(f"[ERROR] Verification failed: {e}")

if __name__ == "__main__":
    verify()
