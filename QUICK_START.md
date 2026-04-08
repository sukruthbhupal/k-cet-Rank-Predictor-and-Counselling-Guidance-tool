# ⚡ Quick Reference Card

## 🚀 Start the App (One Command!)

```bash
cd /Users/sukruthbhupal/Documents/Coding/kcet-rank-predictor
./START_APP.sh
```

Then open: **http://localhost:8080**

---

## 🔧 Manual Commands

| Task | Command |
|------|---------|
| **Activate Environment** | `source /Users/sukruthbhupal/Documents/Coding/kcet-rank-predictor/.venv/bin/activate` |
| **Start Backend** | `python -m uvicorn backend.app:app --host 127.0.0.1 --port 8000` |
| **Start Frontend** | `cd frontend && python -m http.server 8080 --bind 127.0.0.1` |
| **Train Model** | `python backend/ml/train.py` |
| **Check Health** | `curl http://127.0.0.1:8000/health` |
| **Kill Backend** | `lsof -ti :8000 \| xargs kill -9` |
| **Kill Frontend** | `lsof -ti :8080 \| xargs kill -9` |

---

## 📋 Test the API

### Predict Rank
```bash
curl -X POST "http://127.0.0.1:8000/predict-rank" \
  -H "Content-Type: application/json" \
  -d '{"physics_marks":50,"chemistry_marks":48,"math_marks":52,"board_percentage":85,"category":"General"}'
```

### Get Colleges
```bash
curl -X POST "http://127.0.0.1:8000/recommend-colleges" \
  -H "Content-Type: application/json" \
  -d '{"rank":5000,"category":"General","branches":["Computer Science"],"cities":[],"budget_tier":"all"}'
```

### Check Status
```bash
curl http://127.0.0.1:8000/health
```

---

## 📁 Key Files

| File | Purpose |
|------|---------|
| `frontend/index.html` | Main UI |
| `frontend/app.js` | Frontend logic |
| `backend/app.py` | API server |
| `backend/ml/model.pkl` | ML model |
| `backend/data/cutoffs_sample.csv` | College data |
| `START_APP.sh` | Automated startup |

---

## ✅ System Status

**Last Check**: Backend running (PID 19428), all systems healthy

| Component | Status |
|-----------|--------|
| Backend API | ✅ Running on :8000 |
| ML Model | ✅ Loaded (12 MB) |
| College Data | ✅ 330 colleges loaded |
| Frontend | ✅ Ready on :8080 |
| Health Check | ✅ All green |

---

## ⚠️ Common Issues

| Problem | Solution |
|---------|----------|
| "Failed to connect to API" | Ensure backend runs: `./START_APP.sh` |
| "Port 8000 in use" | Kill: `lsof -ti :8000 \| xargs kill -9` |
| "Module not found" error | Run from project root: `cd kcet-rank-predictor && ...` |
| "Model not loaded" | Retrain: `python backend/ml/train.py` |
| "No colleges found" for high ranks | CSV only covers up to rank ~100k |

---

## 🎯 Next Steps

1. **To expand college data** (ranks 100k–150k):
   - Option A: Agent fetches public lists
   - Option B: You provide CSV data

2. **To improve ML accuracy**:
   - Provide real KCET marks → official rank pairs
   - We'll retrain the model

3. **To customize API URL**:
   - Edit `frontend/app.js` line: `const API_BASE_URL = 'http://localhost:8000'`

---

## 📚 Documentation

- **Full Setup**: Read `SETUP_GUIDE.md`
- **Current Status**: Read `DEPLOYMENT_NOTES.md`
- **Project Info**: Read `README.md`

---

**Everything is ready! Run `./START_APP.sh` and navigate to http://localhost:8080 🎓**
