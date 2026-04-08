# KCET Rank Predictor & Counselling Guidance Tool

A comprehensive web application for Karnataka CET students to predict their rank and get personalized college recommendations based on their performance.

## Features

- **Rank Prediction**: ML-based rank prediction from KCET scores and board percentage
- **College Recommendations**: Smart college suggestions categorized into Safe/Target/Reach
- **Advanced Filtering**: Filter by branch, city, category, and budget tier
- **Counselling Guidance**: Built-in tips for college selection strategy
- **Uncertainty Estimation**: Prediction ranges (P10-P90) for better decision making

## Project Structure

```
kcet-rank-predictor/
├── backend/
│   ├── app.py                 # FastAPI application
│   ├── ml/
│   │   ├── train.py          # Model training script
│   │   └── model.pkl         # Trained model (generated)
│   ├── data/
│   │   ├── cutoffs_sample.csv    # College cutoff data
│   │   └── training_data.csv     # Synthetic training data (generated)
│   └── requirements.txt      # Python dependencies
├── frontend/
│   ├── index_enhanced.html  # Main HTML page (enhanced)
│   ├── styles_enhanced.css  # Enhanced styling
│   └── app_enhanced.js      # Frontend logic (enhanced)
└── README.md                # This file
```

## Setup Instructions

### Prerequisites

- Python 3.8+
- pip
- Modern web browser

### Backend Setup

1. **Navigate to backend directory**:
   ```bash
   cd backend
   ```

2. **Create virtual environment** (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Train the ML model**:
   ```bash
   python ml/train.py
   ```
   This will:
   - Generate synthetic training data
   - Train a Random Forest model
   - Save the model as `ml/model.pkl`
   - Display training metrics

5. **Start the API server**:
   ```bash
   uvicorn app:app --reload --host 0.0.0.0 --port 8000
   ```
   
   The API will be available at `http://localhost:8000`
   - API docs: `http://localhost:8000/docs`

### Frontend Setup

1. **Navigate to frontend directory**:
   ```bash
   cd frontend
   ```

2. **Serve static files** (choose one method):

   **Option A: Python HTTP Server**
   ```bash
   python -m http.server 8080
   ```
   Access at `http://localhost:8080`

   **Option B: Live Server (VS Code)**
   - Install "Live Server" extension
   - Right-click `index.html` → "Open with Live Server"

   **Option C: GitHub Pages**
   - Push to GitHub
   - Enable GitHub Pages in repository settings
   - Update API URL in `app.js` to your deployed backend

## Usage Guide

### 1. Predict Your Rank

1. Enter your KCET subject-wise marks (Physics, Chemistry, Math/Biology)
2. Enter your board percentage (PUC/12th)
3. Select your category (General/SC/ST/OBC/etc.)
4. Click **"Predict My Rank"**

The system will show:
- **Predicted Rank**: Most likely rank
- **Best Case (P10)**: Optimistic estimate (10th percentile)
- **Worst Case (P90)**: Conservative estimate (90th percentile)
- Explanation of factors affecting prediction

### 2. Get College Recommendations

1. After rank prediction, or enter rank manually
2. Select preferred branch(es)
3. Choose city preference (optional)
4. Select category and budget tier
5. Click **"Get Recommendations"**

Results are categorized as:
- 🟢 **Safe Colleges**: High chance of admission (rank < 80% of cutoff)
- 🟡 **Target Colleges**: Good chance (rank 80-100% of cutoff)
- 🔴 **Reach Colleges**: Ambitious choices (rank 100-120% of cutoff)

### 3. Counselling Guidance

View built-in tips on:
- How to use Safe/Target/Reach strategy
- Factors to consider when choosing colleges
- Common mistakes to avoid

## API Documentation

### Endpoints

#### `POST /predict-rank`

Predict KCET rank from scores.

**Request Body**:
```json
{
  "physics_marks": 55,
  "chemistry_marks": 58,
  "math_marks": 60,
  "board_percentage": 85.5,
  "category": "General"
}
```

**Response**:
```json
{
  "predicted_rank": 12500,
  "p10_rank": 10000,
  "p90_rank": 15000,
  "kcet_score": 173,
  "explanation": "Your rank is primarily influenced by...",
  "confidence": "medium"
}
```

#### `POST /recommend-colleges`

Get personalized college recommendations.

**Request Body**:
```json
{
  "rank": 12500,
  "category": "General",
  "branches": ["Computer Science", "Information Science"],
  "cities": ["Bangalore", "Mysore"],
  "budget_tier": "medium"
}
```

**Response**:
```json
{
  "safe_colleges": [...],
  "target_colleges": [...],
  "reach_colleges": [...],
  "guidance": "Apply to 60% safe, 30% target, 10% reach colleges..."
}
```

## Data Information

### Training Data

The model is trained on synthetic data simulating:
- 5000+ student records
- KCET scores (0-180)
- Board percentages (40-100%)
- Category-wise rank variations
- Realistic rank distributions

### College Cutoff Data

Sample dataset includes:
- 100+ engineering colleges across Karnataka
- Popular branches (CSE, ISE, ECE, Mechanical, Civil, etc.)
- Multiple cities (Bangalore, Mysore, Mangalore, etc.)
- Category-wise cutoffs (General, SC, ST, OBC, etc.)
- Fee tiers (low, medium, high, premium)

## Development

### Adding New Features

1. **Backend**: Edit `backend/app.py`
2. **ML Model**: Modify `backend/ml/train.py` and retrain
3. **Frontend**: Update HTML/CSS/JS files in `frontend/`

### Updating College Data

Edit `backend/data/cutoffs_sample.csv`:
- Add new colleges/branches
- Update cutoff ranks
- Modify fee information

Then restart the backend server.

## Deployment

### Backend Deployment (Railway/Render/Heroku)

1. Add `Procfile`:
   ```
   web: uvicorn backend.app:app --host 0.0.0.0 --port $PORT
   ```

2. Deploy and note the API URL

### Frontend Deployment (GitHub Pages/Netlify/Vercel)

1. Update `API_BASE_URL` in `frontend/app.js` to your deployed backend
2. Push to GitHub or deploy directly

## Troubleshooting

### Backend Issues

**Port already in use**:
```bash
uvicorn app:app --reload --port 8001
```

**CORS errors**:
- Backend already includes CORS middleware
- Ensure frontend uses correct API URL

**Model not found**:
```bash
python ml/train.py  # Retrain the model
```

### Frontend Issues

**API connection failed**:
- Check backend is running
- Verify API_BASE_URL in `app.js`
- Check browser console for errors

**Styling issues**:
- Clear browser cache
- Check `styles.css` is loaded

## Contributing

Feel free to enhance this project:
- Add more sophisticated ML models
- Include actual KCET historical data
- Add seat matrix information
- Implement user authentication
- Add college comparison features

## License

This is an educational project. Use freely for learning and non-commercial purposes.

## Acknowledgments

- Built with FastAPI, scikit-learn, and vanilla JavaScript
- Synthetic data based on KCET pattern analysis
- Designed for Karnataka engineering aspirants

---

**Note**: This tool provides estimates based on synthetic data. For official information, always refer to KEA (Karnataka Examinations Authority) official website.# k-cet-rank-perdictor
# k-cet-rank-perdictor2.0
# k-cet-rank-perdictor2.0
# k-cet-rank-perdictor2.0
