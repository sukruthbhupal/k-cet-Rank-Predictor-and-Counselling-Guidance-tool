from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List
from pathlib import Path
import pickle
import numpy as np
import uvicorn
import csv

# pandas is optional (not required; fallback CSV loader available)
try:
    import pandas as pd  # type: ignore[import-not-found]
except Exception:
    pd = None  # type: ignore[assignment]

BASE_DIR = Path(__file__).parent

app = FastAPI(
    title="KCET Rank Predictor API",
    description="Predict KCET rank and get college recommendations",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------- Model loading --------------------
MODEL_PATH = BASE_DIR / "ml" / "model.pkl"
model = None
if MODEL_PATH.exists():
    try:
        # if the file is empty it's likely a corrupted/partial pickle — ignore it
        try:
            size = MODEL_PATH.stat().st_size
        except Exception:
            size = 0

        if size == 0:
            print(f"⚠️ Model file exists but is empty ({MODEL_PATH}) — ignoring and using fallback.")
            try:
                MODEL_PATH.unlink()
            except Exception:
                pass
            model = None
        else:
            with open(MODEL_PATH, "rb") as f:
                model = pickle.load(f)
            print("✓ Model loaded:", MODEL_PATH)
    except Exception as e:
        print("⚠️ Failed to load model:", e)
        model = None
else:
    print("⚠️ Model not found, using deterministic fallback. Run: python ml/train.py")

# -------------------- Cutoff data loading --------------------
CUTOFF_PATH = BASE_DIR / "data" / "cutoffs_sample.csv"
if CUTOFF_PATH.exists():
    try:
        if pd is not None:
            # pandas path
            cutoffs_df = pd.read_csv(CUTOFF_PATH)

            # ensure expected columns exist
            for col in ['college_name', 'city', 'branch', 'university_type', 'fees_tier', 'category']:
                if col not in cutoffs_df.columns:
                    cutoffs_df[col] = ""

            # numeric normalization
            if 'closing_rank' in cutoffs_df.columns:
                cutoffs_df['closing_rank'] = (
                    pd.to_numeric(cutoffs_df['closing_rank'], errors='coerce')
                    .fillna(999999)
                    .astype(int)
                )
            else:
                cutoffs_df['closing_rank'] = 999999

            if 'intake' in cutoffs_df.columns:
                cutoffs_df['intake'] = (
                    pd.to_numeric(cutoffs_df['intake'], errors='coerce')
                    .fillna(0)
                    .astype(int)
                )
            else:
                cutoffs_df['intake'] = 0

            # strings
            for c in ['college_name', 'city', 'branch', 'university_type', 'fees_tier', 'category']:
                cutoffs_df[c] = cutoffs_df[c].astype(str).fillna("").str.strip()

            print(f"✓ Loaded {len(cutoffs_df)} colleges from {CUTOFF_PATH} (pandas)")
        else:
            # fallback: tiny CSV loader into list-of-dicts
            rows = []
            with open(CUTOFF_PATH, newline='', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                for r in reader:
                    # ensure keys
                    for col in [
                        'college_name', 'city', 'branch',
                        'university_type', 'fees_tier', 'category',
                        'closing_rank', 'intake'
                    ]:
                        if col not in r or r[col] is None:
                            r[col] = ""

                    # normalize numeric fields
                    try:
                        r['closing_rank'] = int(float(r.get('closing_rank') or 0)) \
                            if r.get('closing_rank') not in (None, '', 'nan') else 999999
                    except Exception:
                        r['closing_rank'] = 999999

                    try:
                        r['intake'] = int(float(r.get('intake') or 0)) \
                            if r.get('intake') not in (None, '', 'nan') else 0
                    except Exception:
                        r['intake'] = 0

                    # strip strings
                    for c in ['college_name', 'city', 'branch', 'university_type', 'fees_tier', 'category']:
                        v = r.get(c, '')
                        r[c] = str(v).strip()

                    rows.append(r)

            cutoffs_df = rows
            print(f"✓ Loaded {len(cutoffs_df)} colleges from {CUTOFF_PATH} (csv fallback)")
    except Exception as e:
        print("⚠️ Failed to read cutoffs:", e)
        if pd is not None:
            cutoffs_df = pd.DataFrame()
        else:
            cutoffs_df = []
else:
    print("⚠️ Cutoff data not found at", CUTOFF_PATH)
    # Don't call pd.DataFrame() if pandas is not installed
    if pd is not None:
        cutoffs_df = pd.DataFrame()
    else:
        cutoffs_df = []

# -------------------- Category multipliers --------------------
CATEGORY_MULTIPLIERS = {
    "general": 1.0,
    "obc": 0.85,
    "sc": 0.70,
    "st": 0.65,
    "cat-1": 0.90,
    "2a": 0.88,
    "2b": 0.83,
    "3a": 0.80,
    "3b": 0.78
}

# -------------------- Pydantic models --------------------
class RankPredictionRequest(BaseModel):
    physics_marks: float = Field(..., ge=0, le=60)
    chemistry_marks: float = Field(..., ge=0, le=60)
    math_marks: float = Field(..., ge=0, le=60)
    board_percentage: float = Field(..., ge=0, le=100)
    category: str = Field(default="General")

class RankPredictionResponse(BaseModel):
    predicted_rank: int
    p10_rank: int
    p90_rank: int
    kcet_score: float
    explanation: str
    confidence: str

class CollegeRecommendationRequest(BaseModel):
    rank: int = Field(..., gt=0)
    category: str = Field(default="General")
    branches: List[str] = Field(default=[])
    cities: List[str] = Field(default=[])
    budget_tier: str = Field(default="all")

class CollegeInfo(BaseModel):
    college_name: str
    city: str
    branch: str
    closing_rank: int
    intake: int
    university_type: str
    fees_tier: str
    admission_probability: str
    rank_gap: int

class CollegeRecommendationResponse(BaseModel):
    safe_colleges: List[CollegeInfo]
    target_colleges: List[CollegeInfo]
    reach_colleges: List[CollegeInfo]
    guidance: str
    total_options: int

# -------------------- Endpoints --------------------
@app.get("/")
async def root():
    return {
        "message": "KCET Rank Predictor API",
        "status": "running",
        "endpoints": {
            "predict_rank": "/predict-rank",
            "recommend_colleges": "/recommend-colleges",
            "docs": "/docs",
            "health": "/health"
        }
    }

# -------------------- Rank prediction --------------------
def fallback_predict_rank(features: np.ndarray) -> float:
    kcet_score = float(features[0, 0])
    board_pct = float(features[0, 1])
    base = 200000 - (kcet_score * 900) - (board_pct * 250)
    return max(1.0, float(int(base)))

@app.post("/predict-rank", response_model=RankPredictionResponse)
async def predict_rank(req: RankPredictionRequest):
    kcet_score = req.physics_marks + req.chemistry_marks + req.math_marks

    features = np.array(
        [[kcet_score, req.board_percentage, req.physics_marks, req.chemistry_marks, req.math_marks]],
        dtype=float
    )

    if model is not None:
        try:
            base_pred = float(model.predict(features)[0])
        except Exception:
            base_pred = fallback_predict_rank(features)
    else:
        base_pred = fallback_predict_rank(features)

    cat_key = str(req.category).strip().lower()
    mult = CATEGORY_MULTIPLIERS.get(cat_key, 1.0)

    adjusted_rank = max(1, int(base_pred * mult))

    # simple uncertainty band
    uncertainty = 0.20
    p10 = max(1, int(adjusted_rank * (1 - uncertainty)))
    p90 = int(adjusted_rank * (1 + uncertainty))

    if kcet_score >= 150:
        confidence = "high"
        conf_text = "very competitive score"
    elif kcet_score >= 120:
        confidence = "medium"
        conf_text = "good score"
    else:
        confidence = "low"
        conf_text = "below average score"

    score_pct = min(100.0, (kcet_score / 180) * 100)
    board_impact = "positively" if req.board_percentage >= 80 else "slightly"

    explanation = (
        f"Your KCET score of {kcet_score:.1f}/180 ({score_pct:.1f}%) and "
        f"{req.board_percentage:.1f}% board marks {board_impact} affect your rank. "
        f"Category: {req.category}. {conf_text}. "
        f"Estimated range: {p10:,} — {p90:,}."
    )

    return RankPredictionResponse(
        predicted_rank=adjusted_rank,
        p10_rank=p10,
        p90_rank=p90,
        kcet_score=kcet_score,
        explanation=explanation,
        confidence=confidence
    )

# -------------------- College recommendation --------------------
@app.post("/recommend-colleges", response_model=CollegeRecommendationResponse)
async def recommend_colleges(req: CollegeRecommendationRequest):

    # --------- Helper: convert row to CollegeInfo ---------
    def to_info(row, prob: str) -> CollegeInfo:
        # row can be dict (fallback) or pandas Series
        get = row.get if isinstance(row, dict) else row.__getitem__
        return CollegeInfo(
            college_name=str(get('college_name') or ""),
            city=str(get('city') or ""),
            branch=str(get('branch') or ""),
            closing_rank=int(get('closing_rank') or 0),
            intake=int(get('intake') or 0),
            university_type=str(get('university_type') or ""),
            fees_tier=str(get('fees_tier') or ""),
            admission_probability=prob,
            rank_gap=int(get('rank_gap') or 0),
        )

    # --------- Fallback path (no pandas, list-of-dicts) ---------
    if pd is None or isinstance(cutoffs_df, list):
        df_list = list(cutoffs_df) if isinstance(cutoffs_df, list) else []

        if not df_list:
            guidance = "No colleges match your filters. Try widening filters or budget_tier='all'."
            return CollegeRecommendationResponse(
                safe_colleges=[], target_colleges=[], reach_colleges=[],
                guidance=guidance, total_options=0
            )

        # Start with all colleges
        filtered = df_list.copy()

        # Apply category filter if specified
        if req.category and str(req.category).strip().lower() != 'all':
            cat = str(req.category).strip().lower()
            cat_filtered = [r for r in filtered if r.get('category', '').strip().lower() == cat]
            # Only apply category filter if it returns results
            if cat_filtered:
                filtered = cat_filtered

        # Apply branch filter only if branches are explicitly selected
        if req.branches and len(req.branches) > 0:
            br = [b.strip().lower() for b in req.branches]
            filtered = [r for r in filtered if r.get('branch', '').strip().lower() in br]

        # Apply city filter only if cities are explicitly selected
        if req.cities and len(req.cities) > 0:
            cities = [c.strip().lower() for c in req.cities]
            filtered = [r for r in filtered if r.get('city', '').strip().lower() in cities]

        # Apply budget filter only if explicitly set to something other than 'all'
        if req.budget_tier and req.budget_tier.lower() != 'all':
            tier = req.budget_tier.strip().lower()
            tier_filtered = [r for r in filtered if r.get('fees_tier', '').strip().lower() == tier]
            # Only apply if we get results
            if tier_filtered:
                filtered = tier_filtered

        if not filtered:
            guidance = "No colleges in database. Please check your search criteria."
            return CollegeRecommendationResponse(
                safe_colleges=[], target_colleges=[], reach_colleges=[],
                guidance=guidance, total_options=0
            )

        # compute rank gap
        for r in filtered:
            try:
                r['rank_gap'] = int(r.get('closing_rank', 0)) - int(req.rank)
            except Exception:
                r['rank_gap'] = 0

        safe_df = [r for r in filtered if int(r.get('closing_rank', 0)) >= req.rank * 1.25]
        target_df = [
            r for r in filtered
            if int(r.get('closing_rank', 0)) >= req.rank * 1.0
            and int(r.get('closing_rank', 0)) < req.rank * 1.25
        ]
        reach_df = [
            r for r in filtered
            if int(r.get('closing_rank', 0)) >= req.rank * 0.83
            and int(r.get('closing_rank', 0)) < req.rank * 1.0
        ]

        # sort descending by closing_rank
        safe_df = sorted(safe_df, key=lambda x: int(x.get('closing_rank', 0)), reverse=True)
        target_df = sorted(target_df, key=lambda x: int(x.get('closing_rank', 0)), reverse=True)
        reach_df = sorted(reach_df, key=lambda x: int(x.get('closing_rank', 0)), reverse=True)

        safe = [to_info(r, "High (80-90%)") for r in safe_df]
        target = [to_info(r, "Good (50-70%)") for r in target_df]
        reach = [to_info(r, "Possible (20-40%)") for r in reach_df]

        # --------- Ensure coverage: at least one college per budget tier and per branch ---------
        try:
            # budgets defined by frontend expectations
            required_budgets = ['low', 'medium', 'high', 'premium']

            # Determine required branches: use requested branches if provided, otherwise
            # use branches present in the filtered set (keeps returned size reasonable)
            if req.branches and len(req.branches) > 0:
                required_branches = [b.strip() for b in req.branches if b.strip()]
            else:
                # derive from filtered rows
                if isinstance(filtered, list):
                    required_branches = sorted({(r.get('branch') or '').strip() for r in filtered if (r.get('branch') or '').strip()})
                else:
                    required_branches = sorted(filtered['branch'].astype(str).str.strip().replace('', None).dropna().unique().tolist())

            # helper to check duplicates by college name
            def already_has(row_or_info):
                # row_or_info may be a CollegeInfo or a dict/Series
                if hasattr(row_or_info, 'college_name'):
                    name = getattr(row_or_info, 'college_name', '')
                elif isinstance(row_or_info, dict):
                    name = row_or_info.get('college_name', '')
                else:
                    try:
                        name = row_or_info['college_name']
                    except Exception:
                        name = ''
                name = (name or '').strip().lower()
                return any((c.college_name or '').strip().lower() == name for c in (safe + target + reach))

            # helper to add a CollegeInfo from a raw row (dict or Series)
            def add_candidate_row(row, prob_label='Possible (20-40%)'):
                info = to_info(row, prob_label)
                if not already_has(info):
                    reach.append(info)

            # Search function: find a candidate row matching criteria with minimal rank gap
            def find_candidate(rows, *, fees_tier=None, branch=None):
                candidates = []
                for r in rows:
                    try:
                        r_branch = (r.get('branch') if isinstance(r, dict) else r['branch'])
                    except Exception:
                        r_branch = ''
                    r_branch = (r_branch or '').strip().lower()

                    try:
                        r_tier = (r.get('fees_tier') if isinstance(r, dict) else r['fees_tier'])
                    except Exception:
                        r_tier = ''
                    r_tier = (r_tier or '').strip().lower()

                    if fees_tier and r_tier != fees_tier:
                        continue
                    if branch and r_branch != branch:
                        continue

                    # compute numeric closing_rank safely
                    try:
                        closing_raw = (r.get('closing_rank') if isinstance(r, dict) else r['closing_rank'])
                        if closing_raw in (None, '', 'nan'):
                            closing = 999999
                        else:
                            closing = int(float(closing_raw))
                    except Exception:
                        closing = 999999

                    candidates.append((abs(closing - int(req.rank)), closing, r))

                if not candidates:
                    return None
                candidates.sort(key=lambda x: (x[0], -x[1]))
                return candidates[0][2]

            # source rows to search from: filtered (list or DataFrame rows)
            search_rows = filtered if filtered is not None else (cutoffs_df if cutoffs_df is not None else [])
            # normalize to list of dict-like for iteration
            if not isinstance(search_rows, list):
                # pandas DataFrame -> list of dicts
                search_rows = [r[1] for r in search_rows.iterrows()] if hasattr(search_rows, 'iterrows') else []

            # Ensure budget coverage
            for b in required_budgets:
                b = b.lower()
                present = any(((c.fees_tier or '').strip().lower() == b) for c in (safe + target + reach))
                if not present:
                    # Prefer candidates within required_branches first
                    candidate = None
                    for br in required_branches:
                        candidate = find_candidate(search_rows, fees_tier=b, branch=br.strip().lower())
                        if candidate:
                            add_candidate_row(candidate, 'Possible (20-40%)')
                            break

                    if not candidate:
                        # fallback to any row with that budget
                        candidate = find_candidate(search_rows, fees_tier=b, branch=None)
                        if candidate:
                            add_candidate_row(candidate, 'Possible (20-40%)')

            # Ensure branch coverage
            for br in required_branches:
                key = (br or '').strip().lower()
                if not key:
                    continue
                present = any(((c.branch or '').strip().lower() == key) for c in (safe + target + reach))
                if not present:
                    candidate = find_candidate(search_rows, branch=key)
                    if candidate:
                        add_candidate_row(candidate, 'Possible (20-40%)')
        except Exception:
            # On any unexpected failure keep existing lists and continue
            pass

    # --------- Pandas path (DataFrame) ---------
    else:
        df = cutoffs_df.copy()

        if df.empty:
            guidance = "No colleges in database."
            return CollegeRecommendationResponse(
                safe_colleges=[], target_colleges=[], reach_colleges=[],
                guidance=guidance, total_options=0
            )

        # Start with all colleges
        filtered = df.copy()

        # Apply category filter if specified
        if req.category and str(req.category).strip().lower() != 'all':
            cat = str(req.category).strip().lower()
            mask = filtered['category'].astype(str).str.strip().str.lower() == cat
            cat_filtered = filtered[mask]
            # Only apply if we get results
            if not cat_filtered.empty:
                filtered = cat_filtered

        # Apply branch filter only if explicitly selected
        if req.branches and len(req.branches) > 0:
            br_lower = [b.strip().lower() for b in req.branches]
            filtered = filtered[
                filtered['branch'].astype(str).str.strip().str.lower().isin(br_lower)
            ]

        # Apply city filter only if explicitly selected
        if req.cities and len(req.cities) > 0:
            cities_lower = [c.strip().lower() for c in req.cities]
            filtered = filtered[
                filtered['city'].astype(str).str.strip().str.lower().isin(cities_lower)
            ]

        # Apply budget filter only if explicitly set to something other than 'all'
        if req.budget_tier and req.budget_tier.lower() != 'all':
            tier = req.budget_tier.strip().lower()
            tier_filtered = filtered[
                filtered['fees_tier'].astype(str).str.strip().str.lower() == tier
            ]
            # Only apply if we get results
            if not tier_filtered.empty:
                filtered = tier_filtered

        if filtered.empty:
            guidance = "No colleges match your filters. Try widening your search."
            return CollegeRecommendationResponse(
                safe_colleges=[], target_colleges=[], reach_colleges=[],
                guidance=guidance, total_options=0
            )

        # Make a defensive copy to avoid pandas SettingWithCopyWarning when modifying
        filtered = filtered.copy()

        # ensure closing_rank is int
        filtered['closing_rank'] = filtered['closing_rank'].astype(int)

        # rank gap
        filtered['rank_gap'] = filtered['closing_rank'] - int(req.rank)

        # safe / target / reach
        safe_df = filtered[filtered['closing_rank'] >= req.rank * 1.25]
        target_df = filtered[
            (filtered['closing_rank'] >= req.rank * 1.0) &
            (filtered['closing_rank'] < req.rank * 1.25)
        ]
        reach_df = filtered[
            (filtered['closing_rank'] >= req.rank * 0.83) &
            (filtered['closing_rank'] < req.rank * 1.0)
        ]

        safe_df = safe_df.sort_values('closing_rank', ascending=False)
        target_df = target_df.sort_values('closing_rank', ascending=False)
        reach_df = reach_df.sort_values('closing_rank', ascending=False)

        safe = [to_info(r, "High (80-90%)") for _, r in safe_df.iterrows()]
        target = [to_info(r, "Good (50-70%)") for _, r in target_df.iterrows()]
        reach = [to_info(r, "Possible (20-40%)") for _, r in reach_df.iterrows()]

    # --------- Guidance text ---------
    total = len(safe) + len(target) + len(reach)
    if total == 0:
        guidance = "No close matches found. Remove filters or expand rank."
    elif len(safe) == 0:
        guidance = "No safe colleges — broaden preferences or apply to more target/reach colleges."
    else:
        guidance = f"Found {total} options — {len(safe)} safe, {len(target)} target, {len(reach)} reach."

    return CollegeRecommendationResponse(
        safe_colleges=safe,
        target_colleges=target,
        reach_colleges=reach,
        guidance=guidance,
        total_options=total
    )

# -------------------- Health check --------------------
@app.get("/health")
async def health_check():
    if isinstance(cutoffs_df, list):
        total = len(cutoffs_df)
        loaded = total > 0
    else:
        loaded = not getattr(cutoffs_df, 'empty', True)
        total = len(cutoffs_df) if loaded else 0

    return {
        "status": "healthy",
        "model_loaded": model is not None,
        "cutoff_data_loaded": loaded,
        "total_colleges": total,
    }

# -------------------- Run server --------------------
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
