# setup.py
import subprocess
import sys

def setup():
    print("🚀 Setting up AI Tax Planner...")
    
    # 1. Create virtual environment
    subprocess.run([sys.executable, "-m", "venv", "venv"])
    
    # 2. Activate and install
    pip_cmd = ["./venv/Scripts/pip" if sys.platform == "win32" else "./venv/bin/pip"]
    
    packages = [
        "huggingface-hub==0.20.3",
        "sentence-transformers==2.2.2",
        "faiss-cpu==1.7.4",
        "streamlit==1.28.0",
        "requests",
        "pandas",
        "plotly"
    ]
    
    for package in packages:
        subprocess.run([*pip_cmd, "install", package])
    
    # 3. Create directories
    import os
    os.makedirs("rag", exist_ok=True)
    os.makedirs("tax_docs", exist_ok=True)
    os.makedirs("data", exist_ok=True)
    
    print("\n✅ Setup complete!")
    print("\n📋 Next steps:")
    print("1. Activate venv: .\\venv\\Scripts\\activate (Windows) or source venv/bin/activate (Mac/Linux)")
    print("2. Run: streamlit run app.py")

if __name__ == "__main__":
    setup()