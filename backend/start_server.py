#!/usr/bin/env python3
"""
Development server startup script for HiddenLanka FastAPI backend.
"""
import os
import sys
import subprocess
import platform

def check_python_version():
    """Check if Python version is 3.8 or higher."""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        sys.exit(1)
    print(f"✅ Python {sys.version.split()[0]} detected")

def create_virtual_environment():
    """Create virtual environment if it doesn't exist."""
    venv_path = "venv"
    if not os.path.exists(venv_path):
        print("📦 Creating virtual environment...")
        subprocess.run([sys.executable, "-m", "venv", venv_path])
        print("✅ Virtual environment created")
    else:
        print("✅ Virtual environment already exists")

def activate_virtual_environment():
    """Get activation command for virtual environment."""
    if platform.system() == "Windows":
        return "venv\\Scripts\\activate"
    else:
        return "source venv/bin/activate"

def install_dependencies():
    """Install Python dependencies."""
    print("📥 Installing dependencies...")
    
    # Determine pip command
    if platform.system() == "Windows":
        pip_cmd = "venv\\Scripts\\pip"
    else:
        pip_cmd = "venv/bin/pip"
    
    subprocess.run([pip_cmd, "install", "-r", "requirements.txt"])
    print("✅ Dependencies installed")

def setup_environment():
    """Setup environment variables."""
    if not os.path.exists(".env"):
        print("⚙️ Creating .env file from template...")
        if platform.system() == "Windows":
            subprocess.run(["copy", ".env.example", ".env"], shell=True)
        else:
            subprocess.run(["cp", ".env.example", ".env"])
        print("✅ Environment file created")
        print("🔧 Please edit .env file with your configuration")
    else:
        print("✅ Environment file exists")

def initialize_databases():
    """Initialize databases if requested."""
    print("\n🗄️ Database Initialization")
    print("-" * 30)
    response = input("Do you want to initialize databases? (y/N): ").strip().lower()
    
    if response in ['y', 'yes']:
        print("🚀 Initializing databases...")
        
        # Determine python command
        if platform.system() == "Windows":
            python_cmd = "venv\\Scripts\\python"
        else:
            python_cmd = "venv/bin/python"
        
        try:
            result = subprocess.run([python_cmd, "init_db.py"], capture_output=True, text=True)
            if result.returncode == 0:
                print("✅ Databases initialized successfully!")
            else:
                print("⚠️ Database initialization completed with warnings")
                print("Check the logs above for details")
        except Exception as e:
            print(f"❌ Database initialization failed: {e}")
            print("You can run 'python init_db.py' manually later")
    else:
        print("⏭️ Skipping database initialization")
        print("💡 You can run 'python init_db.py' later to initialize databases")

def start_server():
    """Start the FastAPI development server."""
    print("🚀 Starting HiddenLanka FastAPI server...")
    print("📍 Server will be available at: http://localhost:8000")
    print("📖 API Documentation at: http://localhost:8000/docs")
    print("📋 Alternative docs at: http://localhost:8000/redoc")
    print("\n🔥 Press Ctrl+C to stop the server\n")
    
    # Determine python command
    if platform.system() == "Windows":
        python_cmd = "venv\\Scripts\\python"
    else:
        python_cmd = "venv/bin/python"
    
    subprocess.run([
        python_cmd, 
        "-m", "uvicorn", 
        "app.main:app", 
        "--reload", 
        "--host", "0.0.0.0",
        "--port", "8000"
    ])

def main():
    """Main startup function."""
    print("🎯 HiddenLanka FastAPI Backend Startup")
    print("=" * 50)
    
    # Check requirements
    check_python_version()
    
    # Setup development environment
    create_virtual_environment()
    install_dependencies()
    setup_environment()
    initialize_databases()
    
    print("\n" + "=" * 50)
    print("🎉 Setup completed successfully!")
    print("=" * 50)
    
    # Start server
    start_server()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Server stopped. Thank you for using HiddenLanka!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)