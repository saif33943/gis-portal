import requests
import json

# Test the search API with Dutch data
def test_search():
    base_url = "http://localhost:8000"
    
    # Test queries for Dutch data
    test_queries = [
        "parks near Almere",
        "wildlife sanctuaries in Flevoland", 
        "heritage sites around Lelystad",
        "schools in Zeewolde"
    ]
    
    print("🧪 Testing GIS Portal Search API")
    print("=" * 50)
    
    for query in test_queries:
        print(f"\n🔍 Testing: '{query}'")
        
        try:
            response = requests.post(
                f"{base_url}/search",
                json={"query": query},
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Success! Found {len(data.get('features', []))} results")
                print(f"   Parsed: {data.get('parsed', {})}")
                
                for feature in data.get('features', []):
                    props = feature.get('properties', {})
                    print(f"   📍 {props.get('name')} ({props.get('category')})")
            else:
                print(f"❌ Error: {response.status_code} - {response.text}")
                
        except Exception as e:
            print(f"❌ Exception: {e}")

if __name__ == "__main__":
    test_search()
