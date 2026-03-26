# JambuGPT Installation Guide

## 🚨 **Current Issue: Python/pip Installation Problem**

The error you're seeing is due to a Python/pip installation issue on your system. Here are the solutions:

## 🔧 **Solution 1: Use the Simple Demo (Recommended for now)**

I've created a simple version that works without any external dependencies:

### **Quick Start:**
```bash
# Run the simple demo
python simple_app.py
```

Or double-click: `run_simple.bat` (Windows) or `run_simple.ps1` (PowerShell)

Then open: http://localhost:5000

## 🔧 **Solution 2: Fix Python/pip Installation**

### **Option A: Reinstall Python**
1. Download Python from: https://python.org/downloads/
2. **IMPORTANT**: Check "Add Python to PATH" during installation
3. Restart your terminal/command prompt
4. Try: `python --version` and `pip --version`

### **Option B: Use Python Launcher**
```bash
# Try using py instead of python
py -m pip install flask openai python-dotenv requests gunicorn
```

### **Option C: Use Virtual Environment**
```bash
# Create virtual environment
python -m venv jambugpt_env

# Activate it (Windows)
jambugpt_env\Scripts\activate

# Install packages
pip install -r requirements.txt
```

## 🔧 **Solution 3: Alternative Installation Methods**

### **Using Conda (if you have Anaconda/Miniconda)**
```bash
conda install flask openai requests
```

### **Using pip3 (if available)**
```bash
pip3 install flask openai python-dotenv requests gunicorn
```

## 🚀 **Running the Full Version (After fixing pip)**

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up environment:**
   ```bash
   # Copy the example file
   copy env.example .env
   
   # Edit .env and add your OpenAI API key
   OPENAI_API_KEY=your_actual_api_key_here
   ```

3. **Run the application:**
   ```bash
   python app.py
   ```

4. **Open browser:**
   Go to: http://localhost:5000

## 🆘 **Troubleshooting**

### **"No module named 'pip'"**
- Reinstall Python with "Add to PATH" checked
- Or use: `python -m ensurepip --upgrade`

### **"Permission denied"**
- Run terminal as Administrator
- Or use: `pip install --user flask openai`

### **"Python not found"**
- Add Python to your system PATH
- Or use full path: `C:\Python\python.exe`

## 📱 **Current Working Solution**

**Use the simple demo for now:**
```bash
python simple_app.py
```

This gives you a working chatbot interface without any dependency issues!

## 🔮 **Next Steps**

1. **Immediate**: Use `simple_app.py` for a working demo
2. **Later**: Fix your Python/pip installation
3. **Finally**: Run the full version with `app.py`

---

**The simple demo is fully functional and gives you a great chatbot experience!** 🎉

