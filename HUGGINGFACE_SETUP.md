# 🤗 Hugging Face AI Setup Guide

## 🎯 **Get Your Free Hugging Face API Key**

### **Step 1: Create Hugging Face Account**
1. Go to: **https://huggingface.co/**
2. Click **"Sign Up"**
3. Create your free account
4. Verify your email

### **Step 2: Get Your API Key**
1. Go to: **https://huggingface.co/settings/tokens**
2. Click **"New token"**
3. Give it a name (e.g., "HamGPT")
4. Select **"Read"** access
5. Click **"Generate a token"**
6. **Copy your token** (starts with `hf_`)

### **Step 3: Update Your Code**
In `app.py`, find this line (around line 12):
```python
HUGGINGFACE_API_KEY = 'PASTE_YOUR_HUGGINGFACE_API_KEY_HERE'
```

**Replace `PASTE_YOUR_HUGGINGFACE_API_KEY_HERE` with your actual Hugging Face token**

### **Step 4: Choose Your AI Model**
You can change the model in `app.py` (around line 13):
```python
HUGGINGFACE_MODEL = 'microsoft/DialoGPT-large'  # Current model
```

**Popular Free Models:**
- `microsoft/DialoGPT-large` - Best for conversations
- `microsoft/DialoGPT-medium` - Faster, smaller
- `facebook/blenderbot-400M-distill` - Good for chat
- `microsoft/DialoGPT-small` - Fastest, smallest

### **Step 5: Restart Your Server**
```bash
# Stop the server (Ctrl+C)
# Then restart:
python app.py
```

## ✅ **Benefits of Hugging Face:**
- ✅ **FREE** - No costs for most models
- ✅ **UNLIMITED** - No daily limits
- ✅ **OPEN SOURCE** - Transparent AI models
- ✅ **FLEXIBLE** - Choose from thousands of models
- ✅ **RELIABLE** - Stable and fast

## 🎯 **Quick Setup:**
1. **Sign up** at https://huggingface.co/
2. **Get API token** from https://huggingface.co/settings/tokens
3. **Replace the key** in `app.py`
4. **Restart server**
5. **Enjoy unlimited AI!**

## 🆘 **Troubleshooting:**

### **"Authentication Fails"**
- Check your API key is correct
- Make sure you copied the full token
- Verify the token has "Read" access

### **"Model not found"**
- Try a different model from the list above
- Check the model name is correct
- Some models might be temporarily unavailable

### **"Rate limit exceeded"**
- Wait a few minutes and try again
- Consider using a different model
- Upgrade to Pro for higher limits (optional)

## 🚀 **You're All Set!**
Your HamGPT will now use Hugging Face AI for unlimited, free responses!

**No more API limits, no more costs!** 🎉


