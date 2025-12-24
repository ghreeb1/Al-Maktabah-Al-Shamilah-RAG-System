
import pyarrow as pa
import os
import sys

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

DATA_FILE = r"d:\Projects\Final_V1\backend\books\shamela_books_info-train.arrow"

def inspect_keys():
    if not os.path.exists(DATA_FILE):
        print(f"File not found: {DATA_FILE}")
        return

    print(f"Inspecting: {DATA_FILE}")
    try:
        # Try stream
        with pa.ipc.open_stream(DATA_FILE) as reader:
            batch = next(reader, None)
            if batch:
                df = batch.to_pandas()
                print("\nGeneric Keys found in first batch:")
                print(df.columns.tolist())
                print("\nFirst record sample (safe print):")
                record = df.iloc[0].to_dict()
                for k, v in record.items():
                    try:
                        print(f"{k}: {str(v).encode('utf-8', errors='replace').decode('utf-8')[:100]}...") 
                    except:
                        print(f"{k}: <encoding error>")
                return
    except Exception as e:
        print(f"Stream read failed: {e}")

    try:
        # Try file
        with pa.ipc.open_file(DATA_FILE) as reader:
             batch = reader.get_batch(0)
             df = batch.to_pandas()
             print("\nKeys found (via file mode):")
             print(df.columns.tolist())
             print("\nFirst record sample:")
             print(df.iloc[0].to_dict())
    except Exception as e:
        print(f"File read failed: {e}")

if __name__ == "__main__":
    inspect_keys()
