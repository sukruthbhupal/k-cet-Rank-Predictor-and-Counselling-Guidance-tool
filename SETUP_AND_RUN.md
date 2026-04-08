# KCET Rank Predictor - Setup & Run Instructions

## System Status

✅ **Backend**: Working on http://localhost:8000  
✅ **Frontend**: Working on http://localhost:5500  
✅ **CORS**: Configured and tested  
⚠️ **Model**: Using fallback predictor (scikit-learn build failed on Python 3.14)  
✅ **Cutoff Data**: Loaded (99 colleges from CSV)

---

## Quick Start

### Option 1: Automated Start (Recommended)

Run both frontend and backend with a single command:

```bash
cd /Users/sukruthbhupal/Documents/Coding/kcet-rank-predictor

# Terminal 1: Start Backend
cd backend
bash -c 'source venv/bin/activate && python app.py'

# Terminal 2: Start Frontend (in a new terminal)
cd frontend
python3 -m http.server 5500
```

Then open your browser and visit: **http://localhost:5500**

---

### Option 2: Manual Start

**Backend:**
```bash
cd /Users/sukruthbhupal/Documents/Coding/kcet-rank-predictor/backend
./venv/bin/python app.py
# Runs on http://localhost:8000
```

**Frontend (in new terminal):**
```bash
cd /Users/sukruthbhupal/Documents/Coding/kcet-rank-predictor/frontend
python3 -m http.server 5500
# Serves on http://localhost:5500
```

---

## Architecture

### Backend (`/backend`)
- **Framework**: FastAPI
- **Server**: Uvicorn
- **Port**: 8000
- **Endpoints**:
  - `GET /health` - Check API status and data loading
  - `POST /predict-rank` - Predict KCET rank from marks
  - `POST /recommend-colleges` - Get college recommendations

### Frontend (`/frontend`)
- **Type**: Static HTML/CSS/JavaScript
- **Port**: 5500 (via Python HTTP server)
- **API calls**: Uses `http://localhost:8000`

---

## Data Files

- **Cutoffs**: `/backend/data/cutoffs_sample.csv` (99 colleges, 7 columns)
  - Columns: college_name, city, branch, closing_rank, intake, university_type, fees_tier, category
  - Loaded automatically on backend startup

- **Model**: `/backend/ml/model.pkl`
  - Status: Empty/unused (scikit-learn failed to build on Python 3.14)
  - Fallback: Deterministic rank calculator (no model needed)

---

## Troubleshooting

### "Failed to fetch" error in frontend
- **Cause**: Backend not running or not accessible
- **Fix**: 
  1. Ensure backend is running on port 8000: `lsof -i :8000`
  2. Ensure frontend is served from a web server (port 5500)
  3. Check that `API_BASE_URL` in `/frontend/app.js` is `http://localhost:8000`

### Backend won't start
- **Cause**: Missing dependencies or port already in use
- **Fix**:
  ```bash
  # Check if port 8000 is in use
  lsof -i :8000
  
  # Kill any existing process
  kill <PID>
  
  # Ensure venv dependencies are installed
  cd backend
  ./venv/bin/pip install -r requirements.txt
  ```

### Model not loading (⚠️ warning at startup)
- **Status**: Expected and safe to ignore
- **Reason**: scikit-learn failed to compile on Python 3.14 macOS
- **Impact**: App uses fallback deterministic predictor instead of trained ML model
- **Solution** (optional): 
  - Use Python 3.11 or 3.10 instead
  - Or run `python backend/ml/train.py` with a compatible Python version

---

## API Usage Examples

### Predict Rank

```bash
curl -X POST http://localhost:8000/predict-rank \
  -H "Content-Type: application/json" \
  -d '{
    "physics_marks": 50,
    "chemistry_marks": 52,
    "math_marks": 55,
    "board_percentage": 85,
    "category": "General"
  }'
```

**Response:**
```json
{
  "predicted_rank": 37450,
  "p10_rank": 29960,
  "p90_rank": 44940,
  "kcet_score": 157.0,
  "confidence": "high",
  "explanation": "Your KCET score of 157.0/180 (87.2%)..."
}
```

### Get College Recommendations

```bash
curl -X POST http://localhost:8000/recommend-colleges \
  -H "Content-Type: application/json" \
  -d '{
    "rank": 37450,
    "category": "General",
    "branches": ["Computer Science"],
    "cities": [],
    "budget_tier": "all"
  }'
```

**Response:**
```json
{
  "safe_colleges": [],
  "target_colleges": [
    {
      "college_name": "East West Institute of Technology",
      "city": "Bangalore",
      "branch": "Computer Science",
      "closing_rank": 40000,
      "intake": 120,
      "university_type": "Private",
      "fees_tier": "low",
      "admission_probability": "Good (50-70%)",
      "rank_gap": 2550
    }
  ],
  "reach_colleges": [...],
  "guidance": "...",
  "total_options": 4
}
```

### Health Check

```bash
curl http://localhost:8000/health
```

**Response:**
```json
{
  "status": "healthy",
  "model_loaded": false,
  "cutoff_data_loaded": true,
  "total_colleges": 99
}
```

---

## Environment Details

- **Python Version**: 3.14 (system)
- **Venv Location**: `/backend/venv`
- **OS**: macOS
- **Shell**: zsh

---

## Known Issues

1. **scikit-learn build failure**: On Python 3.14, scikit-learn 1.3.2 fails to compile due to Cython/NumPy compatibility. Workaround: Use Python 3.11/3.10 or skip model training.
2. **Model file empty**: The `backend/ml/model.pkl` is empty; the app safely ignores it and uses the fallback predictor.

---

## Next Steps

1. **Test the UI**: Open http://localhost:5500 and try predicting a rank
2. **Verify recommendations**: After prediction, check college suggestions
3. **(Optional) Retrain model**: If you want the trained ML model, use Python 3.11/3.10:
   ```bash
   # Install Python 3.11
   brew install python@3.11
   /opt/homebrew/bin/python3.11 -m venv backend/venv_311
   source backend/venv_311/bin/activate
   pip install -r backend/requirements.txt
   python backend/ml/train.py
   ```

---

## File Structure

```
kcet-rank-predictor/
├── backend/
│   ├── app.py                    # FastAPI server
│   ├── requirements.txt           # Python dependencies
│   ├── venv/                      # Virtual environment
│   ├── ml/
│   │   ├── train.py              # Model training script
│   │   └── model.pkl             # Trained model (empty, uses fallback)
│   └── data/
│       └── cutoffs_sample.csv    # College cutoff data
├── frontend/
│   ├── index.html                # Main UI
│   ├── app.js                    # JavaScript logic
│   └── styles.css                # Styling
└── SETUP_AND_RUN.md             # This file
```

---

**Last Updated**: 28 Nov 2025  
**Status**: ✅ Fully Functional (with fallback predictor)
