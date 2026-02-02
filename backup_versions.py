#!/usr/bin/env python3
"""
ElevenLabs Agent Version Backup Script (Standalone)

Backs up all versions of an agent across all branches.

Output files:
  - JSON config: {timestamp}_{version_id}.json
  - Prompt (MD):  {timestamp}_v{seq}_PROMPT_{version_id}.md

Usage:
    python backup_versions.py --agent-id agent_xxx              # Backup specific agent
    python backup_versions.py --agent-id agent_xxx --dry-run    # Show what would be backed up
"""

import json
import os
import sys
import argparse
import time
from datetime import datetime
from pathlib import Path
from typing import Optional
import urllib.request
import urllib.error
import ssl

# Configuration
ELEVENLABS_API_BASE = "https://api.elevenlabs.io/v1/convai"
SCRIPT_DIR = Path(__file__).parent.resolve()
VERSIONS_DIR = SCRIPT_DIR  # Output to script's folder

# Try to get SSL context with certificates
def get_ssl_context():
    """Create SSL context with proper certificate handling for macOS."""
    try:
        # Try using certifi if available (recommended)
        try:
            import certifi
            return ssl.create_default_context(cafile=certifi.where())
        except ImportError:
            pass
        
        # Try default context
        return ssl.create_default_context()
    except Exception:
        # Fallback: unverified context (not ideal but works)
        # This is needed on some macOS Python installations
        print("  WARNING: Using unverified SSL context. Install certifi for better security:")
        print("    pip install certifi")
        return ssl._create_unverified_context()


def get_api_key():
    """Get API key from environment or .env.local file in script directory."""
    api_key = os.environ.get("ELEVENLABS_API_KEY")
    if api_key:
        return api_key
    
    # Look for .env or .env.local in the same directory as the script
    for env_name in [".env", ".env.local"]:
        env_file = SCRIPT_DIR / env_name
        if env_file.exists():
            break
    else:
        env_file = SCRIPT_DIR / ".env"  # default
    if env_file.exists():
        with open(env_file) as f:
            for line in f:
                if line.startswith("ELEVENLABS_API_KEY="):
                    return line.split("=", 1)[1].strip().strip('"\'')
    
    raise ValueError("ELEVENLABS_API_KEY not found in environment or .env.local")


def api_request(endpoint: str, api_key: str) -> dict:
    """Make an API request to ElevenLabs."""
    url = f"{ELEVENLABS_API_BASE}{endpoint}"
    req = urllib.request.Request(url, headers={"xi-api-key": api_key})
    
    # Get SSL context with proper certificate handling
    ssl_context = get_ssl_context()
    
    try:
        with urllib.request.urlopen(req, context=ssl_context) as response:
            return json.loads(response.read().decode())
    except urllib.error.HTTPError as e:
        print(f"  ERROR: {e.code} - {e.reason} for {endpoint}")
        return None
    except urllib.error.URLError as e:
        print(f"  ERROR: {e.reason} for {endpoint}")
        return None


def sanitize_filename(name: str) -> str:
    """Sanitize a string for use as a filename."""
    for char in ['/', '\\', ':', '*', '?', '"', '<', '>', '|']:
        name = name.replace(char, '_')
    return name


def get_saved_versions(agent_dir: Path) -> set:
    """Get set of already saved version IDs for an agent."""
    saved = set()
    if agent_dir.exists():
        for branch_dir in agent_dir.iterdir():
            if branch_dir.is_dir():
                for f in branch_dir.glob("*.json"):
                    stem = f.stem
                    if "agtvrsn_" in stem:
                        version_id = "agtvrsn_" + stem.split("agtvrsn_")[1]
                        saved.add(version_id)
    return saved


def extract_prompt(agent_data: dict) -> Optional[str]:
    """Extract the prompt from agent config and return it with proper formatting."""
    try:
        prompt = agent_data.get("conversation_config", {}).get("agent", {}).get("prompt", {}).get("prompt")
        if prompt:
            return prompt
    except (KeyError, TypeError):
        pass
    return None


def backup_agent(agent_id: str, api_key: str, dry_run: bool = False) -> dict:
    """Backup all versions of an agent."""
    stats = {"branches": 0, "versions_found": 0, "versions_saved": 0, "errors": 0}
    
    # Get agent info
    agent_data = api_request(f"/agents/{agent_id}", api_key)
    if not agent_data:
        stats["errors"] += 1
        return stats
    
    agent_name = sanitize_filename(agent_data.get("name", agent_id))
    agent_dir = Path(VERSIONS_DIR) / agent_name
    
    print(f"\n📦 Agent: {agent_data.get('name')} ({agent_id})")
    
    # Get saved versions
    saved_versions = get_saved_versions(agent_dir)
    
    # Get all branches
    branches_data = api_request(f"/agents/{agent_id}/branches", api_key)
    if not branches_data:
        stats["errors"] += 1
        return stats
    
    branches = branches_data.get("results", [])
    stats["branches"] = len(branches)
    
    for branch in branches:
        branch_id = branch["id"]
        branch_name = sanitize_filename(branch.get("name", branch_id))
        
        print(f"  📂 Branch: {branch_name}")
        
        # Get branch details (includes version history)
        branch_details = api_request(f"/agents/{agent_id}/branches/{branch_id}", api_key)
        if not branch_details:
            stats["errors"] += 1
            continue
        
        versions = branch_details.get("most_recent_versions", [])
        stats["versions_found"] += len(versions)
        
        branch_dir = agent_dir / branch_name
        
        for version in versions:
            version_id = version["id"]
            timestamp = version.get("time_committed_secs", 0)
            description = version.get("version_description", "")
            seq_no = version.get("seq_no_in_branch", 0)
            creator_name = version.get("access_info", {}).get("creator_name", "Unknown")
            
            # Check if already saved
            if version_id in saved_versions:
                continue
            
            # Format timestamp for filename
            dt = datetime.fromtimestamp(timestamp)
            ts_str = dt.strftime("%Y%m%d_%H%M%S")
            
            # Filename format: {timestamp}_{version_id}.json
            json_filename = f"{ts_str}_{version_id}.json"
            json_filepath = branch_dir / json_filename
            
            # Prompt filename format: {timestamp}_v{seq_no}_PROMPT_{version_id}.md
            prompt_filename = f"{ts_str}_v{seq_no}_PROMPT_{version_id}.md"
            prompt_filepath = branch_dir / prompt_filename
            
            if dry_run:
                print(f"    [DRY RUN] Would save: v{seq_no} - {description[:50]}...")
                stats["versions_saved"] += 1
                continue
            
            # Fetch full agent config at this version
            agent_at_version = api_request(f"/agents/{agent_id}?version_id={version_id}", api_key)
            if not agent_at_version:
                stats["errors"] += 1
                continue
            
            # Add version metadata
            agent_at_version["_backup_metadata"] = {
                "version_id": version_id,
                "branch_id": branch_id,
                "branch_name": branch["name"],
                "seq_no_in_branch": seq_no,
                "version_description": description,
                "published_by": creator_name,
                "time_committed": timestamp,
                "time_committed_iso": dt.isoformat(),
                "backed_up_at": datetime.now().isoformat(),
            }
            
            # Save JSON
            branch_dir.mkdir(parents=True, exist_ok=True)
            with open(json_filepath, "w", encoding="utf-8") as f:
                json.dump(agent_at_version, f, indent=2, ensure_ascii=False)
            
            # Extract and save prompt as markdown
            prompt = extract_prompt(agent_at_version)
            if prompt:
                prompt_header = f"""# Agent Prompt - v{seq_no}

**Version ID:** `{version_id}`  
**Branch:** {branch["name"]}  
**Published by:** {creator_name}  
**Committed:** {dt.isoformat()}  
**Description:** {description}

---

"""
                with open(prompt_filepath, "w", encoding="utf-8") as f:
                    f.write(prompt_header + prompt)
            
            print(f"    ✅ Saved: v{seq_no} - {description[:50]}...")
            stats["versions_saved"] += 1
            
            # Small delay to avoid rate limiting
            time.sleep(0.2)
    
    return stats


def main():
    parser = argparse.ArgumentParser(description="Backup ElevenLabs agent versions")
    parser.add_argument("--agent-id", required=True, help="Agent ID to backup (required)")
    parser.add_argument("--dry-run", action="store_true", help="Show what would be backed up")
    args = parser.parse_args()
    
    try:
        api_key = get_api_key()
    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)
    
    print(f"{'[DRY RUN] ' if args.dry_run else ''}Backing up agent {args.agent_id}...")
    
    stats = backup_agent(args.agent_id, api_key, args.dry_run)
    
    print(f"\n{'=' * 50}")
    print(f"Summary:")
    print(f"  Branches scanned: {stats['branches']}")
    print(f"  Versions found: {stats['versions_found']}")
    print(f"  Versions saved: {stats['versions_saved']}")
    if stats["errors"]:
        print(f"  Errors: {stats['errors']}")


if __name__ == "__main__":
    main()
