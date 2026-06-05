import os
import time
import json
import requests
from dotenv import load_dotenv

load_dotenv()

N8N_URL = os.getenv("N8N_URL", "http://localhost:5678").rstrip("/")
N8N_API_KEY = os.getenv("N8N_API_KEY")

HEADERS = {
    "X-N8N-API-KEY": N8N_API_KEY,
    "Content-Type": "application/json"
}

WORKFLOWS_DIR = os.path.join(os.path.dirname(__file__), "..", "n8n", "workflows")

def wait_for_n8n():
    print(f"Waiting for n8n to be healthy at {N8N_URL}...")
    max_retries = 30
    for i in range(max_retries):
        try:
            # We can use /api/v1/workflows or healthz to check
            response = requests.get(f"{N8N_URL}/api/v1/workflows", headers=HEADERS, timeout=5)
            if response.status_code in [200, 401]:
                # 401 means it's up but auth is required/failed. Let it pass to fail explicitly later
                print("n8n is up and running!")
                return True
        except requests.ConnectionError:
            pass
        
        print(f"n8n not ready, waiting... ({i+1}/{max_retries})")
        time.sleep(2)
        
    print("❌ Timed out waiting for n8n to start.")
    return False

def sync_workflows():
    # Fetch all remote workflows
    response = requests.get(f"{N8N_URL}/api/v1/workflows", headers=HEADERS)
    if response.status_code != 200:
        print(f"❌ Failed to fetch workflows. Ensure N8N_API_KEY is correct. Status: {response.status_code}")
        print(response.text)
        return

    remote_workflows = response.json().get('data', [])
    # Map by name for easy lookup
    remote_map = {wf['name']: wf for wf in remote_workflows}

    # Iterate through local JSON files
    for filename in os.listdir(WORKFLOWS_DIR):
        if not filename.endswith(".json"):
            continue

        file_path = os.path.join(WORKFLOWS_DIR, filename)
        with open(file_path, "r") as f:
            local_wf = json.load(f)

        name = local_wf.get("name")
        
        # Prepare payload for n8n (only nodes, connections, settings are needed, active shouldn't be overridden in PUT usually, but we will activate explicitly)
        payload = {
            "name": name,
            "nodes": local_wf.get("nodes", []),
            "connections": local_wf.get("connections", {}),
            "settings": local_wf.get("settings", {})
        }

        if name in remote_map:
            remote_wf = remote_map[name]
            remote_id = remote_wf["id"]

            print(f"🔄 Updating '{name}'...")
            res = requests.put(f"{N8N_URL}/api/v1/workflows/{remote_id}", headers=HEADERS, json=payload)
            if res.status_code == 200:
                print(f"✅ Successfully updated '{name}'.")
            else:
                print(f"❌ Failed to update '{name}': {res.text}")
            
            # Ensure it is active
            if not remote_wf.get("active"):
                print(f"⚡ Activating '{name}'...")
                requests.post(f"{N8N_URL}/api/v1/workflows/{remote_id}/activate", headers=HEADERS)

        else:
            print(f"✨ Creating '{name}'...")
            res = requests.post(f"{N8N_URL}/api/v1/workflows", headers=HEADERS, json=payload)
            if res.status_code == 200:
                new_wf = res.json()
                new_id = new_wf["id"]
                print(f"✅ Successfully created '{name}'.")
                
                print(f"⚡ Activating '{name}'...")
                requests.post(f"{N8N_URL}/api/v1/workflows/{new_id}/activate", headers=HEADERS)
            else:
                print(f"❌ Failed to create '{name}': {res.text}")

if __name__ == "__main__":
    if not N8N_API_KEY or N8N_API_KEY == "your_n8n_api_key_here":
        print("⚠️ Warning: N8N_API_KEY is not set or using default value. Authentication may fail.")
        
    if wait_for_n8n():
        sync_workflows()
