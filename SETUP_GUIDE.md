# 🎓 KCET Rank Predictor & College Counselling Tool

A full-stack application to predict KCET ranks and get college recommendations based on your entrance exam score, marks, and preferences.

## ✨ Features

- **Rank Prediction**: Predicts your KCET rank from physics, chemistry, math marks and board percentage
- **College Recommendations**: Suggests colleges in Safe/Target/Reach categories based on your rank
- **Comprehensive Counselling**: Tips, FAQs, interactive checklist, and action plans
- **Flexible Filters**: Filter by branch, city, university type, and budget tier
- **Smart Categorization**: Classifies colleges into Safe (high admission chance), Target (realistic), and Reach (aspirational)

## 📋 System Requirements

- **Python**: 3.8+ (tested on 3.14)
- **OS**: macOS, Linux, or Windows (with slight path adjustments)
- **RAM**: 500MB+ (for ML model)
- **Disk**: ~50MB (for dependencies and model)

## 🚀 Quick Start

### Option 1: Automated Startup (Recommended)

```bash
cd /Users/sukruthbhupal/Documents/Coding/kcet-rank-predictor
./START_APP.sh
```

This script will:
1. ✓ Check virtual environment
2. ✓ Train the ML model (if missing)
3. ✓ Start Backend API (port 8000)
4. ✓ Start Frontend Server (port 8080)
5. ✓ Open http://localhost:8080 in your browser

### Option 2: Manual Startup

#### Step 1: Set Up Virtual Environment

```bash
cd /Users/sukruthbhupal/Documents/Coding/kcet-rank-predictor

# Create virtual environment (if not exists)
python3 -m venv .venv

# Activate it
source .venv/bin/activate  # macOS/Linux
# OR on Windows: .venv\Scripts\activate

# Install dependencies
pip install -r backend/requirements.txt
```

#### Step 2: Train the ML Model

```bash
cd backend
python ml/train.py
cd ..
```

This generates `backend/ml/model.pkl` (trained Random Forest model).

#### Step 3: Start Backend API

```bash
python -m uvicorn backend.app:app --host 127.0.0.1 --port 8000 --reload
```

Expected output:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
✓ Model loaded: backend/ml/model.pkl
✓ Loaded 330 colleges from backend/data/cutoffs_sample.csv
```

#### Step 4: Start Frontend Server (in a new terminal)

```bash
cd frontend
python -m http.server 8080 --bind 127.0.0.1
```

Expected output:
```
Serving HTTP on 127.0.0.1 port 8080
```

#### Step 5: Open in Browser

Navigate to: **http://localhost:8080**

---

## 🔍 Testing the API

### Test 1: Health Check

```bash
curl http://127.0.0.1:8000/health
```

Response:
```json
{
  "status": "healthy",
  "model_loaded": true,
  "cutoff_data_loaded": true,
  "total_colleges": 330
}
```

### Test 2: Predict Rank

```bash
curl -X POST "http://127.0.0.1:8000/predict-rank" \
  -H "Content-Type: application/json" \
  -d '{
    "physics_marks": 50,
    "chemistry_marks": 48,
    "math_marks": 52,
    "board_percentage": 85,
    "category": "General"
  }'
```

Response:
```json
{
  "predicted_rank": 5818,
  "p10_rank": 4654,
  "p90_rank": 6981,
  "kcet_score": 150.0,
  "confidence": "high",
  "explanation": "Your KCET score of 150.0/180 (83.3%) and 85.0% board marks positively affect your rank..."
}
```

### Test 3: Get College Recommendations

```bash
curl -X POST "http://127.0.0.1:8000/recommend-colleges" \
  -H "Content-Type: application/json" \
  -d '{
    "rank": 5000,
    "category": "General",
    "branches": ["Computer Science", "Mechanical Engineering"],
    "cities": [],
    "budget_tier": "all"
  }'
```

---

## 🐛 Troubleshooting

### Issue: "Failed to connect to API"

**Cause**: Backend is not running or using a different URL

**Fix**:
1. Ensure backend is running on port 8000
2. Check if port 8000 is in use:
   ```bash
   lsof -i :8000
   ```
3. Kill any process on port 8000:
   ```bash
   lsof -ti :8000 | xargs kill -9
   ```
4. Restart backend

### Issue: "ModuleNotFoundError: No module named 'backend'"

**Cause**: Running uvicorn from the wrong directory

**Fix**: Always run from the project root:
```bash
cd /Users/sukruthbhupal/Documents/Coding/kcet-rank-predictor
python -m uvicorn backend.app:app --host 127.0.0.1 --port 8000
```

### Issue: "No safe colleges found" for high ranks (>100k)

**Cause**: College cutoff data only covers ranks up to ~100k

**Fix**: 
- The college dataset contains ~330 colleges with closing ranks up to ~100k
- For higher ranks, the system shows Target/Reach colleges that are farther but still reachable
- To expand coverage to 150k, we need to add more college entries to `backend/data/cutoffs_sample.csv`
- (Coming soon: expansion to 150k with real college names)

### Issue: Port 8000 or 8080 already in use

```bash
# Kill process on port 8000
lsof -ti :8000 | xargs kill -9

# Kill process on port 8080
lsof -ti :8080 | xargs kill -9
```

### Issue: "pandas" or "scikit-learn" not found

**Fix**:
```bash
source .venv/bin/activate
pip install pandas scikit-learn numpy
```

---

## 📁 Project Structure

```
kcet-rank-predictor/
├── START_APP.sh               # ← Run this to start everything
├── backend/
│   ├── app.py                 # FastAPI application
│   ├── ml/
│   │   ├── train.py           # Model training script
│   │   └── model.pkl          # Trained Random Forest model
│   ├── data/
│   │   ├── cutoffs_sample.csv # College cutoff data
│   │   └── training_data.csv  # Generated training data
│   └── requirements.txt        # Python dependencies
├── frontend/
│   ├── index.html             # Main HTML page
│   ├── app.js                 # Frontend logic
│   ├── styles.css             # Styling
│   └── [other assets]
├── ml/
│   ├── train.py               # Alternative training location
│   └── model.pkl              # Model copy (backup)
└── README.md                  # This file
```

---

## 🔧 Configuration

### Backend API URL

The frontend is configured to connect to the backend at:
```javascript
const API_BASE_URL = 'http://localhost:8000';  // in frontend/app.js
```

To change this (e.g., for remote server):
1. Edit `frontend/app.js`
2. Change `API_BASE_URL` to your server's URL
3. Ensure CORS is enabled on the backend (already configured)

### Model Training Parameters

To retrain the model with different parameters, edit `backend/ml/train.py`:
- `n_samples`: Number of synthetic training samples (default: 5000)
- `n_estimators`: Random Forest trees (default: 100)
- `max_depth`: Tree depth (default: 15)

---

## 📊 Data Fields (College Cutoffs CSV)

Each row in `backend/data/cutoffs_sample.csv` should have:

```
college_name,city,branch,category,year,closing_rank,intake,university_type,fees_tier

Example:
RV College of Engineering,Bangalore,Computer Science,General,2024,1200,180,Autonomous,low
```

| Field | Type | Description |
|-------|------|-------------|
| college_name | string | Name of the college |
| city | string | City (Bangalore, Mysore, Mangalore, etc.) |
| branch | string | Engineering branch (Computer Science, Mechanical, etc.) |
| category | string | Admission category (General, OBC, SC, ST, Cat-1, 2A, 2B, 3A, 3B) |
| year | int | Year of cutoff data |
| closing_rank | int | Final rank cutoff (lower is better) |
| intake | int | Number of seats available |
| university_type | string | Government / Autonomous / Private |
| fees_tier | string | low / medium / high / premium |

---

## 🎯 Model Performance

Current model (trained on 5000 synthetic samples):
- **Training MAE**: ~2,933 ranks
- **Testing MAE**: ~5,821 ranks  
- **R² Score**: 0.9748 (test set)
- **Rank Coverage**: 1 to 200,000

**Note**: The model is trained on synthetic data. For production use, retrain with real historical KCET marks → official ranks data.

---

## 🔐 CORS & Security

CORS (Cross-Origin Resource Sharing) is enabled for all origins in `backend/app.py`:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**For production**, restrict origins:
```python
allow_origins=["https://yourdomain.com"],
```

---

## 📝 API Endpoints

### GET /
Health check and endpoint list

### POST /predict-rank
Predicts KCET rank from marks and board percentage

**Request**:
```json
{
  "physics_marks": 50,
  "chemistry_marks": 48,
  "math_marks": 52,
  "board_percentage": 85,
  "category": "General"
}
```

**Response**:
```json
{
  "predicted_rank": 5818,
  "p10_rank": 4654,
  "p90_rank": 6981,
  "kcet_score": 150.0,
  "confidence": "high",
  "explanation": "..."
}
```

### POST /recommend-colleges
Gets college recommendations based on rank and preferences

**Request**:
```json
{
  "rank": 5000,
  "category": "General",
  "branches": ["Computer Science", "Mechanical Engineering"],
  "cities": [],
  "budget_tier": "all"
}
```

**Response**:
```json
{
  "safe_colleges": [...],
  "target_colleges": [...],
  "reach_colleges": [...],
  "guidance": "Found X options — Y safe, Z target, W reach.",
  "total_options": 50
}
```

### GET /health
Returns API status

---

## 🤝 Contributing

To extend the app:
1. Add more college data to `backend/data/cutoffs_sample.csv`
2. Retrain the model: `python backend/ml/train.py`
3. Restart the backend and test

---

## 📄 License

This project is provided as-is for educational purposes.

---

## ⚠️ Disclaimer

This tool provides **estimates based on synthetic data**. For official counselling information, always refer to:
- **KEA Official Website**: www.kea.kar.nic.in
- **College Official Portals**: Check individual college websites
- **Official Cutoff Notifications**: Published by KEA after each round of counselling

**Always verify information with official sources before making decisions.**

---

## 📧 Support

If you encounter issues:
1. Check this README troubleshooting section
2. Review backend logs: `tail -f /tmp/kcet_backend.log`
3. Ensure all dependencies are installed
4. Try restarting both backend and frontend

---

**Built with ❤️ for KCET aspirants in Karnataka**
