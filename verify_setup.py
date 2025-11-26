import sys
import requests
import json
from config import API_CONFIG

def verify_setup():
    print("\n🔍 VERIFYING GHOST TRADER PRO V4 SETUP...")
    print("="*50)
    
    # 1. Check Ollama Connection
    ollama_url = API_CONFIG['ollama_url'].replace('/api/generate', '/api/tags')
    print(f"📡 Checking Ollama at {ollama_url}...")
    
    try:
        response = requests.get(ollama_url, timeout=5)
        if response.status_code == 200:
            print("✅ Ollama is RUNNING")
            
            # 2. Check Models
            data = response.json()
            models = [m.get('name', '') for m in data.get('models', [])]
            print(f"📚 Installed Models: {', '.join(models)}")
            
            has_llama = any('llama3' in m for m in models)
            has_phi = any('phi' in m for m in models)
            
            if has_llama:
                print("✅ Llama3 (Orchestrator) found")
            else:
                print("❌ Llama3 MISSING - Run: ollama pull llama3")
                
            if has_phi:
                print("✅ Phi3 (Analyzer) found")
            else:
                print("❌ Phi3 MISSING - Run: ollama pull phi3")
                
            if has_llama and has_phi:
                print("\n🚀 DUAL-AI SYSTEM IS READY!")
            else:
                print("\n⚠️  System will run in fallback mode until models are installed.")
                
        else:
            print(f"❌ Ollama returned status {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to Ollama. Is it running?")
        print("   Run 'ollama serve' in a separate terminal.")
    except Exception as e:
        print(f"❌ Error checking Ollama: {e}")

if __name__ == "__main__":
    verify_setup()
