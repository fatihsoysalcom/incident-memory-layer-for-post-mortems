import json
import os
from datetime import datetime

# Olay Analizine Hafıza Katmanı (Incident Analysis Memory Layer)
# This script demonstrates how to maintain a persistent memory layer of past incidents
# to prevent repeating the same mistakes and extract actionable lessons.

MEMORY_FILE = "incident_memory.json"

class IncidentMemoryLayer:
    def __init__(self, storage_file=MEMORY_FILE):
        self.storage_file = storage_file
        self.incidents = self._load_memory()

    def _load_memory(self):
        """Loads historical incident data from persistent storage."""
        if os.path.exists(self.storage_file):
            with open(self.storage_file, "r", encoding="utf-8") as f:
                try:
                    return json.load(f)
                except json.JSONDecodeError:
                    return []
        return []

    def save_memory(self):
        """Saves the current memory state to disk."""
        with open(self.storage_file, "w", encoding="utf-8") as f:
            json.dump(self.incidents, f, indent=4, ensure_ascii=False)

    def record_incident(self, title, root_cause, resolution, tags):
        """Records a new incident along with its root cause and preventive lessons."""
        incident = {
            "id": len(self.incidents) + 1,
            "timestamp": datetime.utcnow().isoformat(),
            "title": title,
            "root_cause": root_cause,
            "resolution": resolution,
            "tags": tags
        }
        self.incidents.append(incident)
        self.save_memory()
        print(f"[Memory Layer] Incident #{incident['id']} recorded successfully.")

    def query_memory(self, keyword):
        """Searches past incidents to find relevant historical context and lessons."""
        keyword = keyword.lower()
        results = []
        for inc in self.incidents:
            if (keyword in inc["title"].lower() or 
                keyword in inc["root_cause"].lower() or 
                keyword in inc["resolution"].lower() or 
                any(keyword in tag.lower() for tag in inc["tags"])):
                results.append(inc)
        return results

# Demonstration of the Memory Layer concept
if __name__ == "__main__":
    # Initialize memory layer
    memory = IncidentMemoryLayer()

    # If memory is empty, seed some historical incidents
    if not memory.incidents:
        print("Seeding initial historical incidents...")
        memory.record_incident(
            title="Database Connection Pool Exhaustion",
            root_cause="Max connections set too low and unclosed cursor objects in legacy worker threads.",
            resolution="Increased pool size to 100, implemented context managers for DB sessions, and added alerts.",
            tags=["database", "postgresql", "connection-pool", "backend"]
        )
        memory.record_incident(
            title="Redis Memory OOM Crash",
            root_cause="Missing eviction policy combined with an un-expireable cache key loop.",
            resolution="Configured allkeys-lru eviction policy and set TTL limits on user session keys.",
            tags=[
                "redis",
                "cache",
                "oom",
                "memory"
            ]
        )

    print("\n--- Querying Memory Layer for 'database' ---")
    matches = memory.query_memory("database")
    for match in matches:
        print(f"-> Found Past Incident #{match['id']}: {match['title']}")
        print(f"   Root Cause: {match['root_cause']}")
        print(f"   Lesson Learned / Resolution: {match['resolution']}\n")

    print("--- Simulating a New Incoming Incident Analysis ---")
    new_issue = "redis"
    print(f"Searching memory for previous occurrences of: {new_issue}")
    history = memory.query_memory(new_issue)
    if history:
        print(f"[!] Warning: Similar incident found in past logs! Leverage past resolution.")
        for h in history:
            print(f"   Past Fix: {h['resolution']}")
    else:
        print("No prior records found. This is a novel incident.")