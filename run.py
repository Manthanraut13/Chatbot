import subprocess
import sys
import os
import time
import shutil

def print_step(step):
    print(f"\n[>>>] {step}...")

def check_requirements():
    print_step("Checking requirements")
    if not shutil.which("node"):
        print("Error: Node.js is not installed. Please install it from https://nodejs.org/")
        sys.exit(1)
    if not shutil.which("npm"):
        print("Error: npm is not installed.")
        sys.exit(1)

def setup_python():
    print_step("Setting up Python environment")
    venv_dir = os.path.join(os.getcwd(), ".venv")
    
    if not os.path.exists(venv_dir):
        print("Creating virtual environment...")
        subprocess.run([sys.executable, "-m", "venv", ".venv"], check=True)
    
    python_exe = os.path.join(venv_dir, "Scripts" if os.name == "nt" else "bin", "python")
    pip_exe = os.path.join(venv_dir, "Scripts" if os.name == "nt" else "bin", "pip")
    
    print("Installing backend dependencies...")
    subprocess.run([pip_exe, "install", "-r", "requirements.txt"], check=True)
    return python_exe

def setup_frontend():
    print_step("Setting up Frontend environment")
    web_dir = os.path.join(os.getcwd(), "web")
    if not os.path.exists(os.path.join(web_dir, "node_modules")):
        print("Installing frontend dependencies (this may take a minute)...")
        subprocess.run(["npm", "install"], cwd=web_dir, shell=True, check=True)

def run_app(python_exe):
    print_step("Launching RAG Chatbot")
    
    backend_cmd = [python_exe, "server.py"]
    frontend_cmd = ["npm", "run", "dev"]
    
    print(f"Starting Backend on http://localhost:8000")
    backend_proc = subprocess.Popen(backend_cmd)
    
    print(f"Starting Frontend on http://localhost:3000")
    frontend_proc = subprocess.Popen(frontend_cmd, cwd=os.path.join(os.getcwd(), "web"), shell=True)
    
    try:
        while True:
            time.sleep(1)
            if backend_proc.poll() is not None:
                print("Backend stopped.")
                break
            if frontend_proc.poll() is not None:
                print("Frontend stopped.")
                break
    except KeyboardInterrupt:
        print("\nShutting down...")
    finally:
        backend_proc.terminate()
        frontend_proc.terminate()

if __name__ == "__main__":
    try:
        check_requirements()
        python_exe = setup_python()
        setup_frontend()
        run_app(python_exe)
    except subprocess.CalledProcessError as e:
        print(f"\nError during setup: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\nAn unexpected error occurred: {e}")
        sys.exit(1)
