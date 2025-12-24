
import sys
import os
import requests
import json

def test_chat():
    url = "http://127.0.0.1:8000/api/chat_assistant"
    
    # Question about a specific topic likely to be in the books
    # Assuming 'shamela' has fiqh or general islamic content
    payload = {
        "message": "ما هي مبطلات الصيام؟", 
        "history": []
    }
    
    print(f"Sending request to {url}...")
    try:
        response = requests.post(url, json=payload)
        if response.status_code == 200:
            data = response.json()
            print("\nResponse:")
            print("-" * 40)
            print(data.get("response"))
            print("-" * 40)
            
            if "**المصادر:**" in data.get("response", ""):
                print("\n[PASS] Sources formatted correctly found in response.")
            else:
                print("\n[WARN] 'المصادر' not found in response. Might have defaulted to footer or no sources found.")
        else:
            print(f"Error: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"Connection error: {e}")
        print("Make sure the backend is running!")

if __name__ == "__main__":
    test_chat()
