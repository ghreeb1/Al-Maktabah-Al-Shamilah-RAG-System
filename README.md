# Al-Maktabah Al-Shamilah RAG System

<div align="center">

![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.9+-green.svg)
![React](https://img.shields.io/badge/react-19.2+-61DAFB.svg)
![Status](https://img.shields.io/badge/status-production-success.svg)

**Advanced Search System for Islamic Arabic Texts**

**Production-grade Retrieval-Augmented Generation (RAG) for Islamic Arabic Texts**

</div>

---

## System Overview

A professional search system combining:
- **Two Databases:** ChromaDB (178,333 documents) + Hadith_db (34,088 hadiths)
- **Smart Models:** multilingual-e5-small for embeddings + gpt-oss:120b-cloud for responses
- **Professional Interface:** React with full Arabic language support
- **Powerful Server:** FastAPI with comprehensive error handling

---

## Key Features

### Advanced Search
- Search across both databases simultaneously
- Smart result ranking
- Automatic book name detection
- Clear source display

### Artificial Intelligence
- Professional answer generation
- Deep context understanding
- Full support for Classical Arabic
- Reliable and documented answers

### Frontend Interface
- Modern and elegant design
- Arabic RTL language support
- User-friendly interface
- Fast and responsive

### Core System
- Advanced text processing
- Multilingual embeddings
- Parallel search
- Stable and reliable server

---

## Statistics

| Item | Value |
|------|-------|
| **Total Documents** | 212,421 |
| **ChromaDB Documents** | 178,333 |
| **Hadith_db Hadiths** | 34,088 |
| **Embedding Model** | intfloat/multilingual-e5-small |
| **Embedding Dimensions** | 384 |
| **Response Model** | gpt-oss:120b-cloud |

---

## Quick Start

### Requirements
```bash
Python 3.9+
Node.js 18+
Ollama (optional - for local responses)
```

### Installation & Running

#### 1. Backend Server
```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Server will run on: `http://127.0.0.1:8000`

#### 2. Frontend
```bash
cd frontend
npm install
npm run dev
```

Frontend will run on: `http://127.0.0.1:5173`

#### 3. Access the System
Open your browser at: `http://127.0.0.1:8000`

---

## Project Structure

```
Project/
├── backend/                    # FastAPI Server
│   ├── app/
│   │   ├── main.py            # Main entry point
│   │   ├── models.py          # Data models
│   │   └── docx_generator.py  # Document generation
│   ├── db.py                  # ChromaDB management
│   ├── hadith_db.py           # Hadith_db management
│   ├── utils.py               # Helper functions
│   ├── ingest.py              # Data loading
│   ├── requirements.txt       # Required libraries
│   └── Hadith_db/             # Hadith data
│
├── frontend/                   # React Application
│   ├── src/
│   │   ├── App.jsx            # Main component
│   │   ├── components/        # Components
│   │   └── index.css          # Styles
│   ├── package.json           # Libraries
│   └── vite.config.js         # Vite configuration
│
├── chroma_db/                 # ChromaDB database
├── docs/                      # Documentation
└── README.md                  # This file
```

---

## Important Settings

### Environment Variables (`backend/.env`)

```env
# LLM API Configuration
LLM_API_KEY=your_api_key_here
LLM_API_URL=http://localhost:11434/v1/chat/completions
LLM_MODEL=gpt-oss:120b-cloud

# Data Configuration
DATA_DIR=path/to/data
CHROMA_PERSIST_DIR=./chroma_db

# Server Configuration
HOST=127.0.0.1
PORT=8000
```

---

## How to Search

### Example 1: Simple Search
```
Query: "Imam Malik"

Result:
- Accurate answer from the model
- Clear sources (Book and chapter)
- Results from both databases
```

### Example 2: Advanced Search
```
Query: "Hadiths about prayer and zakat"

Result:
- Comprehensive and detailed answer
- Multiple sources from Six Books of Hadith
- Smart ranking by relevance
```

---

## Advanced Features

### 1. Smart Book Name Detection
Automatically detects the following books:
- Sahih Bukhari
- Sahih Muslim
- Sunan Abu Dawud
- Sunan Ibn Majah
- Sunan Tirmidhi
- Sunan Nasai

### 2. Combined Search
```
Query → ChromaDB (178K documents) + Hadith_db (34K hadiths)
       ↓
    [Combined Results] → Ranked by Relevance
       ↓
    LLM (gpt-oss:120b-cloud) → Intelligent Answer
```

### 3. Text Processing
- Arabic text cleaning
- Diacritic removal
- Smart paragraph splitting
- Accurate embeddings

---

## Full Documentation

For more information, see the `docs/` folder:

- `API_DOCUMENTATION_AR.md` - API documentation
- `INTEGRATION_GUIDE_AR.md` - Integration guide
- `SETUP_README_AR.md` - Setup guide

---

## Testing

### Test Server
```bash
curl http://127.0.0.1:8000/health
```

### Test Search
```bash
curl -X POST http://127.0.0.1:8000/api/search \
  -H "Content-Type: application/json" \
  -d '{"query": "Imam Malik", "top_k": 10}'
```

---

## Contributing

We welcome contributions! Please:
1. Fork the project
2. Create a new branch
3. Send a Pull Request

---

## License

This project is licensed under the MIT License

---

## Support & Help

For questions or support:
- Check the documentation in the `docs/` folder
- Report bugs and issues
- Suggest improvements

---

## Contact

**Developer:**  

<h2 align="center">Mohamed Khaled</h2>

<p align="center">
  <a href="mailto:qq11gharipqq11@gmail.com" target="_blank">
    <img src="https://img.shields.io/badge/-Gmail-D14836?style=for-the-badge&logo=gmail&logoColor=white"/>
  </a>
  <a href="https://www.linkedin.com/in/mohamed-khaled-3a9021263" target="_blank">
    <img src="https://img.shields.io/badge/-LinkedIn-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white"/>
  </a>
</p>

---

## Project Status

- Search works efficiently
- Sources are displayed correctly
- Answers are accurate and reliable
- Interface is user-friendly
- System is production-ready

---

<div align="center">

**Developed with ♡ for Al-Maktabah Al-Shamilah**

**System is ready for use!**

</div>
