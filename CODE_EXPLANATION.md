# 📖 Code Explanation - Simple & Short

## Overview
This project reads receipts from images and answers questions about them using AI.

---

## File-by-File Breakdown

### 🖼️ **main.py** (The Server)
- **What it does:** Creates a web server that accepts receipt images
- **Simple purpose:** 
  - Receives receipt images from users
  - Extracts data from them
  - Answers questions about receipts
- **Key functions:**
  - `/extract` - Upload image → Get extracted data
  - `/query` - Ask questions about receipts

---

### 🔍 **extractor.py** (The Brain)
- **What it does:** Reads text from receipt images using AI
- **Simple purpose:**
  - Makes the image clearer (sharper & better contrast)
  - Uses Tesseract OCR to read all the text
  - Uses LayoutLMv3 AI model to understand what each text means
  - Cleans up the results (fixes broken numbers, etc.)
- **Returns:** Store name, date, items, prices

---

### 💬 **qa.py** (The Answerer)
- **What it does:** Answers questions about receipts
- **Simple purpose:**
  - Takes your question + receipt data
  - Sends it to Groq API (AI service)
  - Gets back an answer
- **Example:**
  - Question: "What was the total?"
  - Answer: "The total was $50.99"

---

### 📁 **storage.py** (The Memory)
- **What it does:** Saves and loads receipt data
- **Simple purpose:**
  - Stores extracted receipts in a JSON file
  - Retrieves receipts by ID
  - Keeps track of all receipts
- **File:** `receipts_db.json` (local database)

---

### 🎨 **ui.py** (The User Interface)
- **What it does:** Creates a friendly web page
- **Simple purpose:**
  - Upload receipts and see extracted data
  - Ask questions in a chat box
  - Get answers instantly
- **Built with:** Gradio (makes beautiful web interfaces)
- **Access at:** `http://localhost:7860`

---

### 📋 **requirements.txt**
- **What it does:** Lists all Python packages needed
- **Simple purpose:** Install all dependencies with one command:
  ```bash
  pip install -r requirements.txt
  ```

---

### 📚 **LayoutLM_Final.ipynb** (Experimental)
- **What it does:** Jupyter notebook for testing/development
- **Simple purpose:**
  - Testing the LayoutLMv3 model
  - Experimenting with receipt extraction
  - Not needed to run the main app

---

### 📦 **cord-model/** (The AI Model)
- **What it does:** Pre-trained AI model folder
- **Simple purpose:**
  - Contains the LayoutLMv3 model that reads receipts
  - Has label information to understand receipt fields
  - Downloaded once, reused every time

---

## How Everything Works Together 

```
1. User uploads receipt image
          ↓
2. main.py receives it
          ↓
3. extractor.py reads the text & extracts data
          ↓
4. storage.py saves the receipt data
          ↓
5. User asks a question
          ↓
6. qa.py gets answer from AI
          ↓
7. ui.py displays results
```

---

## Quick Summary

| File | Job |
|------|-----|
| `main.py` | Web server (API) |
| `extractor.py` | Reads receipt images with AI |
| `qa.py` | Answers questions with AI |
| `storage.py` | Saves/loads receipt data |
| `ui.py` | Pretty web interface |
| `requirements.txt` | List of packages |
| `LayoutLM_Final.ipynb` | Testing notebook |
| `cord-model/` | AI model files |

---

## To Run This App

1. Install packages: `pip install -r requirements.txt`
2. Add your Groq API key to `.env` file
3. Run: `python main.py`
4. Open browser: `http://localhost:7860`


