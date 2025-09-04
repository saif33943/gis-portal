#!/usr/bin/env python3
"""
Server restart script with proper error handling
"""

import subprocess
import time
import sys
import os

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=60)
        if result.returncode == 0:
            print(f"✅ {description} completed successfully")
            if result.stdout:
                print(f"Output: {result.stdout.strip()}")
            return True
        else:
            print(f"❌ {description} failed")
            print(f"Error: {result.stderr.strip()}")
            return False
    except subprocess.TimeoutExpired:
        print(f"⏰ {description} timed out")
        return False
    except Exception as e:
        print(f"❌ {description} failed with exception: {e}")
        return False

def check_container_status():
    """Check if containers are running"""
    print("🔍 Checking container status...")
    result = subprocess.run("docker compose ps", shell=True, capture_output=True, text=True)
    if result.returncode == 0:
        print("Container status:")
        print(result.stdout)
    else:
        print("Failed to check container status")

def restart_server():
    """Restart the server with proper error handling"""
    print("🚀 Starting server restart process...")
    
    # Step 1: Stop the server container
    if not run_command("docker compose stop server", "Stopping server container"):
        print("⚠️  Failed to stop server, trying to force stop...")
        run_command("docker compose kill server", "Force stopping server container")
    
    # Step 2: Remove the server container to ensure clean restart
    run_command("docker compose rm -f server", "Removing server container")
    
    # Step 3: Rebuild the server container (in case of code changes)
    if not run_command("docker compose build server", "Rebuilding server container"):
        print("⚠️  Build failed, trying to start without rebuild...")
    
    # Step 4: Start the server container
    if not run_command("docker compose up -d server", "Starting server container"):
        print("❌ Failed to start server")
        return False
    
    # Step 5: Wait for server to be ready
    print("⏳ Waiting for server to be ready...")
    time.sleep(10)
    
    # Step 6: Check if server is responding
    print("🔍 Checking if server is responding...")
    try:
        import requests
        response = requests.get("http://localhost:8000/health", timeout=10)
        if response.status_code == 200:
            print("✅ Server is responding correctly")
            return True
        else:
            print(f"⚠️  Server responded with status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Server health check failed: {e}")
        return False

def main():
    """Main restart function"""
    print("=" * 50)
    print("🔧 GIS Portal Server Restart Tool")
    print("=" * 50)
    
    # Check current status
    check_container_status()
    
    # Restart server
    if restart_server():
        print("\n🎉 Server restart completed successfully!")
        print("You can now test the search functionality.")
    else:
        print("\n❌ Server restart failed!")
        print("Please check the logs with: docker compose logs server")
        sys.exit(1)

if __name__ == "__main__":
    main()
