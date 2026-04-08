# KCET Rank Predictor - Current Status & Setup

## ✅ System is LIVE

### Backend Status
- **API Server**: Running on `http://127.0.0.1:8000`
- **Status**: ✅ Healthy
- **Model**: ✅ Loaded (RandomForestRegressor)
- **Data**: ✅ 330 colleges loaded from `backend/data/cutoffs_sample.csv`

### Frontend Status
- **Frontend Server**: Running on `http://127.0.0.1:3000`
- **Status**: ✅ Live and connected
- **Features**: 
  - Rank predictor (physics, chemistry, maths, board %)
  - College recommender (with branch, city, budget filters)
  - Counselling guidance with FAQ accordion
  - Interactive checklist for action planning
  - College card expansion for details

---

## 🎯 Quick Start Commands

### Start Everything (from project root)
```bash
cd /Users/sukruthbhupal/Documents/Coding/kcet-rank-predictor

# Terminal 1: Start Backend
source .venv/bin/activate
python -m uvicorn backend.app:app --host 127.0.0.1 --port 8000

# Terminal 2: Start Frontend
cd frontend
python3 -m http.server 3000

# Terminal 3: Open Browser
# Visit: http://127.0.0.1:3000
```

---

## 📊 Key Features Implemented

### 1. Rank Prediction
- **Input**: Physics (0-60), Chemistry (0-60), Maths (0-60), Board % (0-100), Category
- **Output**: 
  - Predicted rank
  - P10 & P90 confidence bands
  - KCET score normalization
  - Confidence level (high/medium/low)

### 2. College Recommendation
- **Filters**: Branch, City, Budget tier, Category
- **Categories**: Safe / Target / Reach colleges
- **Displayed Info**:
  - College name, city, branch
  - Cutoff rank, intake, type
  - Fee tier, rank gap
  - Admission probability

### 3. Counselling Module
- **FAQ Accordion**: Collapsible Q&A
- **Checklist**: Copy/Download/Reset checklist items
- **Action Plan**: Guide for college selection process
- **Interactive Cards**: Click to expand college details

---

## 📁 Project Structure

```
kcet-rank-predictor/
├── backend/
│   ├── app.py                 # FastAPI application
│   ├── requirements.txt        # Python dependencies
│   ├── data/
│   │   └── cutoffs_sample.csv # 330 college cutoff data
│   └── ml/
│       ├── train.py          # Model training script
│       └── model.pkl         # Serialized RandomForestRegressor
├── frontend/
│   ├── index.html            # Main UI (Google Fonts: Poppins + Inter)
│   ├── styles.css            # Responsive styling
│   ├── app.js                # JavaScript logic (clean & tested)
│   └── ...
├── .venv/                     # Python virtual environment
└── README.md
```

---

## 🔧 Configuration

### API Base URL
- **File**: `frontend/app.js`
- **Current**: `http://localhost:8000`
- **Note**: Hardcoded; change if deploying to different server

### Ports
- **Backend**: `127.0.0.1:8000`
- **Frontend**: `127.0.0.1:3000` (or any port for `http.server`)

---

## 📈 Data Coverage

### Current Cutoff Data
- **Colleges**: 330 (real college names)
- **Rank Range**: 1 to ~100,000
- **Branches**: 8 (CS, IS, EC, EEE, ME, CE, Biotech, IE)
- **Cities**: 7 (Bangalore, Mysore, Mangalore, Hubli, Manipal, Tumkur, Hassan)

### Model Training
- **Dataset**: Synthetic training data (5,000 samples)
- **Algorithm**: Random Forest Regressor
- **Metrics**:
  - Test MAE: ~5,821 ranks
  - R² Score: ~0.9748
  - Prediction Range: 1–200,000 ranks

---

## 🐛 Known Issues & Notes

### Warnings (Non-Critical)
1. **scikit-learn Warning**: "X does not have valid feature names"
   - Occurs during prediction
   - Reason: Model trained without feature names
   - Impact: None on functionality

2. **pandas SettingWithCopyWarning**: Fixed in `backend/app.py`
   - Added defensive DataFrame copy in `recommend_colleges` function

### Pending Enhancements
1. **Expand College Data** (100k–150k rank range)
   - Current max: ~100k
   - Need ~100+ more college entries with realistic cutoff data
   
2. **Retrain Model** (optional, for production)
   - Current model uses synthetic data
   - Real marks→rank pairs would improve accuracy

---

## 🧪 Testing the System

### Test Prediction
```bash
curl -X POST http://127.0.0.1:8000/predict-rank \
  -H "Content-Type: application/json" \
  -d '{
    "physics_marks": 50,
    "chemistry_marks": 48,
    "math_marks": 52,
    "board_percentage": 85,
    "category": "General"
  }'
```

### Test Recommendations
```bash
curl -X POST http://127.0.0.1:8000/recommend-colleges \
  -H "Content-Type: application/json" \
  -d '{
    "rank": 5000,
    "category": "General",
    "branches": ["Computer Science", "Information Science"],
    "cities": ["Bangalore", "Mysore"],
    "budget_tier": "all"
  }'
```

### Test Health
```bash
curl http://127.0.0.1:8000/health
```

---

## 📝 Recent Changes

### File Changes (Latest)
1. **frontend/app.js**
   - ✅ Recreated with clean, working code
   - ✅ Supports FAQ accordion, checklist, college card expand
   - ✅ Health check on load
   - ✅ Form validation & API integration

2. **frontend/index.html**
   - ✅ Added Google Fonts (Poppins + Inter)
   - ✅ Added counselling section with FAQ
   - ✅ Added interactive checklist

3. **frontend/styles.css**
   - ✅ Updated typography (Poppins headings, Inter body)
   - ✅ Added interactive styles for FAQ & cards

4. **backend/app.py**
   - ✅ Fixed pandas SettingWithCopyWarning
   - ✅ Robust DataFrame handling in `recommend_colleges`
   - ✅ Safe closing_rank parsing with fallback

---

## 🚀 Next Steps (User Choice)

### To Expand to 150k Rank Coverage:

**Option A: Agent Fetches Public Lists**
- I can parse public college databases (Wikipedia, AICTE, etc.)
- Extract ~100 colleges with ranks 100k–150k
- Append to `cutoffs_sample.csv`
- Estimated time: 30 minutes

**Option B: User Provides CSV**
- You supply a CSV with same format: `college_name, city, branch, category, year, closing_rank, intake, university_type, fees_tier`
- I validate and import
- Faster & more accurate

---

## 📞 Support

If the system fails to start:

1. **Backend won't start**: 
   - Check Python 3.14 is available
   - Run: `python -m pip install -r backend/requirements.txt`
   - Try: `cd kcet-rank-predictor && python -m uvicorn backend.app:app`

2. **Frontend can't connect**:
   - Ensure backend is running on port 8000
   - Check `frontend/app.js` line 1 for correct API URL
   - Open browser console (F12) for errors

3. **Missing modules**:
   - Activate venv: `source .venv/bin/activate`
   - Reinstall: `pip install -r backend/requirements.txt`

---

**Last Updated**: [Current Session]
**System**: Fully Operational ✅
