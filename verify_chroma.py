
import os
import sys
from dotenv import load_dotenv
import chromadb

# Load env from backend/.env
backend_dir = os.path.join(os.getcwd(), 'backend')
env_path = os.path.join(backend_dir, '.env')
load_dotenv(env_path)

persist_dir = os.getenv("CHROMA_PERSIST_DIR")
print(f"Environment CHROMA_PERSIST_DIR: {persist_dir}")

# Simulate db.py logic
if persist_dir:
    final_path = persist_dir
else:
    final_path = "DEFAULT logic would apply"

print(f"Final Path being used: {final_path}")

try:
    client = chromadb.PersistentClient(path=final_path)
    print("Successfully created PersistentClient")
    
    col_name = "shamilah"
    try:
        col = client.get_collection(col_name)
        print(f"Successfully connected to collection '{col_name}'")
        print(f"Count: {col.count()}")
        
        # Try a small query check if possible, or just list metadata
        if col.count() > 0:
            print("Database has data.")
        else:
            print("Database is empty (might be expected if new).")
            
    except Exception as e:
        print(f"Could not get collection '{col_name}': {e}")
        # List all collections
        cols = client.list_collections()
        print(f"Available collections: {[c.name for c in cols]}")

except Exception as e:
    print(f"Failed to initialize ChromaDB client: {e}")
