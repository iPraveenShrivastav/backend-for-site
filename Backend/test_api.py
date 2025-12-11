"""
Simple test script for the API.
Run this after starting the server to test basic functionality.
"""
import requests
import json
from pathlib import Path

BASE_URL = "http://localhost:8000/api/v1"


def test_health():
    """Test health endpoint."""
    print("Testing health endpoint...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print()


def test_upload(file_path: str):
    """Test document upload."""
    print(f"Testing upload with {file_path}...")
    
    if not Path(file_path).exists():
        print(f"Error: File {file_path} not found")
        return False
    
    # Determine content type
    ext = Path(file_path).suffix.lower()
    if ext == ".pdf":
        content_type = "application/pdf"
    elif ext == ".txt":
        content_type = "text/plain"
    else:
        print(f"Error: Unsupported file type '{ext}'")
        return False
    
    with open(file_path, "rb") as f:
        files = {"file": (Path(file_path).name, f, content_type)}
        response = requests.post(f"{BASE_URL}/upload", files=files)
    
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print()
    return response.status_code == 200


def test_chat(query: str):
    """Test chat endpoint."""
    print(f"Testing chat with query: '{query}'...")
    
    payload = {
        "query": query,
        "chat_history": []
    }
    
    response = requests.post(
        f"{BASE_URL}/chat",
        json=payload,
        headers={"Content-Type": "application/json"}
    )
    
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Answer: {result.get('answer', 'N/A')}")
    print(f"Sources: {result.get('num_sources', 0)}")
    print(f"Citations: {len(result.get('citations', []))}")
    print()


def test_stats():
    """Test stats endpoint."""
    print("Testing stats endpoint...")
    response = requests.get(f"{BASE_URL}/stats")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print()


if __name__ == "__main__":
    print("=" * 50)
    print("Intellex API Test Script")
    print("=" * 50)
    print()
    
    # Test health
    try:
        test_health()
    except Exception as e:
        print(f"Error: {e}")
        print("Make sure the server is running on http://localhost:8000")
        exit(1)
    
    # Test upload (if file provided)
    import sys
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
        if test_upload(file_path):
            # Test chat
            test_chat("What is this document about?")
            test_chat("Summarize the main points.")
            
            # Test stats
            test_stats()
    else:
        print("Usage: python test_api.py <path_to_pdf_or_txt_file>")
        print("Example: python test_api.py sample.pdf")
        print("\nFor interactive mode, use: python test_interactive.py <file_path>")

