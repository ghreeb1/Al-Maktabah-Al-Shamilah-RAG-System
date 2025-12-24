try:
    import chromadb
    from chromadb.config import Settings
    from chromadb.utils import embedding_functions
except Exception as _chromadb_error:
    chromadb = None
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Define persistence directory
# Define persistence directory
# Calculate absolute path to local metadata/chroma_db
current_dir = os.path.dirname(os.path.abspath(__file__))
# Assuming backend/db.py, so up one level is project root
project_root = os.path.dirname(current_dir)
CHROMA_DB_DIR = os.path.join(project_root, "chroma_db")

PERSIST_DIRECTORY = os.getenv("CHROMA_PERSIST_DIR", CHROMA_DB_DIR)
print(f"DEBUG: db.py initialized. PERSIST_DIRECTORY = {PERSIST_DIRECTORY}")
COLLECTION_NAME = "shamilah"
HADITH_COLLECTION_NAME = "hadith"
BOOKS_COLLECTION_NAME = "books"
EMBEDDING_MODEL_NAME = "intfloat/multilingual-e5-small"


def get_chroma_client():
    """
    Returns a persistent ChromaDB client.
    
    Returns:
        chromadb.PersistentClient: Configured ChromaDB client
    """
    # New API for persistent client in ChromaDB 0.4.x+
    if chromadb is None:
        raise RuntimeError(f"ChromaDB client unavailable: {_chromadb_error}")
    client = chromadb.PersistentClient(path=PERSIST_DIRECTORY)
    return client


def get_embedding_function():
    """
    Returns the embedding function for multilingual-e5-small.
    
    Returns:
        Embedding function instance
    """
    if chromadb is None:
        # Return None to indicate no embedding function available for Chroma
        return None
    sentence_transformer_ef = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name=EMBEDDING_MODEL_NAME
    )
    return sentence_transformer_ef


def get_collection(client=None, name=COLLECTION_NAME, create_if_not_exists=True):
    """
    Get or create a ChromaDB collection.
    
    Args:
        client: ChromaDB client (creates new if None)
        name: Name of the collection (default: "shamilah")
        create_if_not_exists: Whether to create collection if it doesn't exist
        
    Returns:
        Collection instance
    """
    if client is None:
        client = get_chroma_client()
    
    embedding_fn = get_embedding_function()
    
    try:
        if create_if_not_exists:
            collection = client.get_or_create_collection(
                name=name,
                embedding_function=embedding_fn,
                metadata={"description": "Al-Maktabah Al-Shamilah collection"}
            )
        else:
            collection = client.get_collection(
                name=name,
                embedding_function=embedding_fn
            )
        return collection
    except Exception as e:
        print(f"Error getting collection: {e}")
        raise


def get_collection_stats():
    """
    Get statistics about the collection.
    
    Returns:
        dict: Collection statistics
    """
    try:
        client = get_chroma_client()
        collection = get_collection(client, create_if_not_exists=False)
        
        count = collection.count()
        
        return {
            "name": COLLECTION_NAME,
            "count": count,
            "embedding_model": EMBEDDING_MODEL_NAME
        }
    except Exception as e:
        return {
            "error": str(e),
            "name": COLLECTION_NAME,
            "count": 0
        }
