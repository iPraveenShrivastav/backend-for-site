"""
Interactive test script for the Intellex Backend API.
Allows you to upload a document and ask questions interactively.
"""
import requests
import requests.exceptions
import json
from pathlib import Path
import sys

BASE_URL = "http://localhost:8000/api/v1"


def check_server():
    """Check if server is running."""
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Cannot connect to server: {e}")
        print("Make sure the server is running: python run.py")
        return False


def upload_document(file_path: str):
    """Upload a document to the server."""
    file_path_obj = Path(file_path)
    
    if not file_path_obj.exists():
        print(f"❌ Error: File '{file_path}' not found")
        return False
    
    # Determine content type
    ext = file_path_obj.suffix.lower()
    if ext == ".pdf":
        content_type = "application/pdf"
    elif ext == ".txt":
        content_type = "text/plain"
    else:
        print(f"❌ Error: Unsupported file type '{ext}'. Only .pdf and .txt are supported.")
        return False
    
    print(f"\n📤 Uploading {file_path_obj.name}...")
    print("   ⏳ This may take a minute for large files (extracting, chunking, embedding)...")
    
    try:
        with open(file_path, "rb") as f:
            files = {"file": (file_path_obj.name, f, content_type)}
            # Increased timeout to 5 minutes for large files and embedding processing
            response = requests.post(f"{BASE_URL}/upload", files=files, timeout=300)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Upload successful!")
            print(f"   📄 File: {result['filename']}")
            print(f"   📦 Chunks created: {result['chunks_created']}")
            print(f"   📊 Total chunks in store: {result['total_chunks']}")
            return True
        else:
            print(f"❌ Upload failed: {response.status_code}")
            print(f"   Error: {response.json().get('detail', 'Unknown error')}")
            return False
    except requests.exceptions.Timeout:
        print(f"❌ Upload timed out after 5 minutes.")
        print(f"   💡 This might happen with very large files.")
        print(f"   💡 Check the server logs to see progress.")
        print(f"   💡 Try with a smaller file first to test.")
        return False
    except Exception as e:
        print(f"❌ Error uploading file: {e}")
        print(f"   💡 Make sure the server is running and check server logs.")
        return False


def ask_question(query: str):
    """Ask a question about the uploaded documents."""
    print(f"\n💬 Question: {query}")
    print("🤔 Thinking...")
    
    try:
        payload = {
            "query": query,
            "chat_history": []
        }
        
        response = requests.post(
            f"{BASE_URL}/chat",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=120  # 2 minutes for LLM processing
        )
        
        if response.status_code == 200:
            result = response.json()
            
            print("\n" + "="*70)
            print("📝 ANSWER:")
            print("="*70)
            print(result['answer'])
            print("="*70)
            
            if result.get('citations'):
                print(f"\n📚 Sources ({result['num_sources']}):")
                for i, citation in enumerate(result['citations'], 1):
                    print(f"\n   [{i}] Source: {citation['source']}")
                    print(f"       Excerpt: {citation['text_excerpt'][:150]}...")
                    print(f"       Similarity: {citation.get('similarity_score', 'N/A'):.4f}")
            
            return True
        else:
            print(f"❌ Error: {response.status_code}")
            try:
                error_detail = response.json().get('detail', 'Unknown error')
                print(f"   {error_detail}")
                
                # Special handling for quota/rate limit errors
                if "quota" in error_detail.lower() or "rate limit" in error_detail.lower():
                    print("\n   💡 Solutions:")
                    print("      • Check your OpenAI account billing: https://platform.openai.com/account/billing")
                    print("      • Add credits or upgrade your plan")
                    print("      • Wait for your quota to reset")
            except:
                print(f"   {response.text}")
            return False
    except Exception as e:
        print(f"❌ Error asking question: {e}")
        return False


def show_stats():
    """Show vector store statistics."""
    try:
        response = requests.get(f"{BASE_URL}/stats")
        if response.status_code == 200:
            stats = response.json().get('data', {})
            print("\n📊 Vector Store Statistics:")
            print(f"   Total chunks: {stats.get('total_chunks', 0)}")
            print(f"   Dimension: {stats.get('dimension', 'N/A')}")
            sources = stats.get('sources', [])
            if sources:
                print(f"   Documents: {', '.join(sources)}")
    except Exception as e:
        print(f"Error getting stats: {e}")


def interactive_mode():
    """Run in interactive question-asking mode."""
    print("\n" + "="*70)
    print("💬 INTERACTIVE MODE")
    print("="*70)
    print("Ask questions about your document. Type 'exit' or 'quit' to stop.")
    print("Type 'stats' to see vector store statistics.")
    print("="*70 + "\n")
    
    while True:
        try:
            query = input("❓ Your question: ").strip()
            
            if not query:
                continue
            
            if query.lower() in ['exit', 'quit', 'q']:
                print("\n👋 Goodbye!")
                break
            
            if query.lower() == 'stats':
                show_stats()
                continue
            
            ask_question(query)
            
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")


def main():
    """Main function."""
    print("="*70)
    print("🚀 Intellex Backend - Interactive Test Script")
    print("="*70)
    
    # Check server
    if not check_server():
        sys.exit(1)
    
    print("✅ Server is running!")
    
    # Get file path
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
    else:
        file_path = input("\n📁 Enter path to your PDF/TXT file: ").strip()
        if not file_path:
            print("❌ No file path provided. Exiting.")
            sys.exit(1)
    
    # Upload document
    if not upload_document(file_path):
        sys.exit(1)
    
    # Show stats
    show_stats()
    
    # Ask initial questions or go interactive
    if len(sys.argv) > 2:
        # Command line mode - ask specific questions
        for query in sys.argv[2:]:
            ask_question(query)
    else:
        # Interactive mode
        interactive_mode()


if __name__ == "__main__":
    main()

