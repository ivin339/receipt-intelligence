# 🧾 Receipt Intelligence

An intelligent receipt extraction and querying system that uses deep learning (LayoutLMv3) to extract structured data from receipt images and leverages LLMs to answer natural language questions about them.

## Features

✅ **Receipt Extraction** - Upload receipt images and automatically extract:
  - Store name
  - Date
  - Menu items & prices
  - Total price
  
✅ **Natural Language Querying** - Ask questions about receipts in plain English  
✅ **Data Storage** - Automatically save and retrieve extracted receipt data  
✅ **Web UI** - User-friendly Gradio interface  
✅ **REST API** - FastAPI backend for programmatic access


## ⚠️ Model Files
The `cord-model/` folder is not included in this repo due to file size.
Download/train the LayoutLMv3 model separately and place it in `cord-model/`.

## Project Structure

```
.
├── main.py                 # FastAPI backend server
├── ui.py                   # Gradio web interface
├── extractor.py            # Receipt extraction using LayoutLMv3
├── qa.py                   # Question answering via Groq API
├── storage.py              # Receipt data persistence
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables (create this)
├── cord-model/             # Pre-trained LayoutLMv3 model
│   ├── config.json
│   ├── label_maps.json
│   ├── model.safetensors
│   ├── preprocessor_config.json
│   ├── tokenizer.json
│   └── tokenizer_config.json
└── LayoutLM_Final.ipynb    # Jupyter notebook (experimental)
```

## Prerequisites

- Python 3.8+
- CUDA-capable GPU (recommended for faster processing)
- Tesseract OCR installed
- API keys (see Setup section)

### Install Tesseract OCR

**Windows:**
1. Download installer from: https://github.com/UB-Mannheim/tesseract/wiki
2. Install to default location: `C:\Program Files\Tesseract-OCR\`

**Linux:**
```bash
sudo apt-get install tesseract-ocr
```

**macOS:**
```bash
brew install tesseract
```

## Setup & Installation

### 1. Clone/Navigate to Project

```bash
cd ""
```

### 2. Create Python Virtual Environment

```bash
python -m venv venv
venv\Scripts\activate  # Windows
# OR
source venv/bin/activate  # Linux/macOS
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key_here
```

**Get your Groq API key:**
- Visit: https://console.groq.com
- Sign up for a free account
- Generate an API key
- Paste it in `.env`

## Running the Application

### Option 1: Full Stack (Recommended)

Run both the FastAPI backend and Gradio UI:

```bash
python main.py
```

Then:
- **API** available at: `http://localhost:8000`
- **API Docs** at: `http://localhost:8000/docs`
- **Gradio UI** available at: `http://localhost:7860`

### Option 2: Backend Only

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Option 3: UI Only

```bash
python ui.py
```

## Usage

### Web Interface (Gradio)

1. **Extract Tab:**
   - Upload a receipt image (JPG, PNG, WebP)
   - Click "Extract"
   - View extracted JSON and receipt ID

2. **Ask Tab:**
   - Enter a question (e.g., "What was the total amount?")
   - Optionally provide a receipt ID
   - Get AI-powered answers based on receipt data

### REST API

**Extract Receipt:**
```bash
curl -X POST "http://localhost:8000/extract" \
  -F "file=@receipt.jpg"
```

Response:
```json
{
  "receipt_id": "550e8400-e29b-41d4-a716-446655440000",
  "extracted": {
    "STORE_NM": "Best Buy",
    "DATE": "2024-03-15",
    "MENU_NM": ["iPhone 15", "USB-C Cable"],
    "MENU_PRICE": ["$799.99", "$12.99"],
    "TOTAL_PRICE": "$812.98"
  }
}
```

**Query Receipt:**
```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"question": "What store was this from?", "receipt_id": "550e8400-e29b-41d4-a716-446655440000"}'
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/extract` | Upload and extract receipt data |
| `POST` | `/query` | Ask questions about receipts |
| `GET` | `/receipts` | Get all stored receipts |
| `GET` | `/receipts/{id}` | Get specific receipt by ID |
| `GET` | `/docs` | Interactive API documentation |

## Technologies Used

- **FastAPI** - REST API framework
- **LayoutLMv3** - Document understanding model for receipt OCR
- **Groq API** - Fast LLM for natural language QA
- **Tesseract OCR** - Text extraction from images
- **Gradio** - Web UI framework
- **PyTorch** - Deep learning framework
- **Pillow** - Image processing
- **python-dotenv** - Environment configuration

## Troubleshooting

### "Tesseract is not installed"
- Ensure Tesseract is installed and path in `extractor.py` line 6 is correct
- Windows default: `C:\Program Files\Tesseract-OCR\tesseract.exe`

### "GROQ_API_KEY not found"
- Create `.env` file with your API key
- Ensure it's in the project root directory

### CUDA out of memory
- Model will automatically fall back to CPU
- For CPU-only mode, uninstall `torch` and install CPU version

### Port already in use
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/macOS
lsof -i :8000
kill -9 <PID>
```

## Dataset

The `cord-model/` pre-trained model is based on the **CORD** (Cash Receipts Dataset):
- Trained on 900+ receipts
- Supports multiple receipt formats and languages
- Optimized for accurate field extraction

## Performance Notes

- **First run**: May take 1-2 minutes (model loading + initialization)
- **Extraction**: 2-5 seconds per receipt (GPU) / 10-15 seconds (CPU)
- **QA Response**: 1-3 seconds via Groq API



## License

This project is provided as-is for educational purposes.

## Support

For issues or questions, check:
1. The `.env` file configuration
2. Tesseract OCR installation
3. Python dependencies version compatibility
4. API key validity (Groq dashboard)

---


