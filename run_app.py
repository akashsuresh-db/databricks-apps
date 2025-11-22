#!/usr/bin/env python3
"""Main application runner to start both backend and frontend."""

import subprocess
import sys
import time
import signal
import os
from concurrent.futures import ThreadPoolExecutor
import threading
from config import settings


class ApplicationRunner:
    """Runner for managing both backend and frontend processes."""
    
    def __init__(self):
        self.backend_process = None
        self.frontend_process = None
        self.executor = ThreadPoolExecutor(max_workers=2)
        
    def run_backend(self):
        """Run the FastAPI backend."""
        try:
            print("🚀 Starting FastAPI backend...")
            self.backend_process = subprocess.Popen([
                sys.executable, "run_backend.py"
            ], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, 
               universal_newlines=True, bufsize=1)
            
            # Stream output
            for line in iter(self.backend_process.stdout.readline, ''):
                if line:
                    print(f"[BACKEND] {line.strip()}")
                    
        except Exception as e:
            print(f"❌ Error starting backend: {e}")
    
    def run_frontend(self):
        """Run the Dash frontend."""
        try:
            # Wait a bit for backend to start
            time.sleep(3)
            print("🎨 Starting Dash frontend...")
            
            self.frontend_process = subprocess.Popen([
                sys.executable, "run_frontend.py"
            ], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
               universal_newlines=True, bufsize=1)
            
            # Stream output
            for line in iter(self.frontend_process.stdout.readline, ''):
                if line:
                    print(f"[FRONTEND] {line.strip()}")
                    
        except Exception as e:
            print(f"❌ Error starting frontend: {e}")
    
    def start(self):
        """Start both services."""
        print("🤖 Starting Databricks Chatbot Application")
        print("=" * 50)
        print(f"Backend will run on: http://{settings.fastapi_host}:{settings.fastapi_port}")
        print(f"Frontend will run on: http://{settings.dash_host}:{settings.dash_port}")
        print("=" * 50)
        
        # Start both services
        backend_future = self.executor.submit(self.run_backend)
        frontend_future = self.executor.submit(self.run_frontend)
        
        # Wait for user interruption
        try:
            print("\n✅ Application started! Press Ctrl+C to stop both services.")
            print(f"🌐 Open your browser and navigate to: http://{settings.dash_host}:{settings.dash_port}")
            
            # Keep main thread alive
            while True:
                time.sleep(1)
                
        except KeyboardInterrupt:
            print("\n🛑 Shutting down application...")
            self.stop()
    
    def stop(self):
        """Stop both services."""
        if self.backend_process:
            print("Stopping backend...")
            self.backend_process.terminate()
            try:
                self.backend_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.backend_process.kill()
        
        if self.frontend_process:
            print("Stopping frontend...")
            self.frontend_process.terminate()
            try:
                self.frontend_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.frontend_process.kill()
        
        self.executor.shutdown(wait=True)
        print("✅ Application stopped.")


def main():
    """Main entry point."""
    # Check if configuration is set up
    if not settings.databricks_host or not settings.databricks_token:
        print("⚠️  Warning: Databricks configuration not found.")
        print("Please set the following environment variables or update config.py:")
        print("- DATABRICKS_HOST")
        print("- DATABRICKS_TOKEN") 
        print("- DATABRICKS_GENIE_SPACE_ID")
        print("\nThe application will start with simulated responses in 3 seconds...")
        
        # Check if running interactively
        import sys
        if sys.stdin.isatty():
            print("Press Enter to continue immediately or Ctrl+C to exit...")
            try:
                import select
                import time
                # Wait for input or timeout after 3 seconds
                ready, _, _ = select.select([sys.stdin], [], [], 3)
                if ready:
                    input()
                else:
                    print("Continuing automatically...")
            except (ImportError, KeyboardInterrupt):
                # On Windows, select doesn't work with stdin, so just wait
                try:
                    input()
                except (EOFError, KeyboardInterrupt):
                    print("\n👋 Goodbye!")
                    return
        else:
            # Running non-interactively, wait 3 seconds and continue
            import time
            time.sleep(3)
            print("Continuing automatically...")
    
    runner = ApplicationRunner()
    
    # Handle graceful shutdown
    def signal_handler(sig, frame):
        print(f"\n🛑 Received signal {sig}. Shutting down...")
        runner.stop()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        runner.start()
    except Exception as e:
        print(f"❌ Application error: {e}")
        runner.stop()


if __name__ == "__main__":
    main()
