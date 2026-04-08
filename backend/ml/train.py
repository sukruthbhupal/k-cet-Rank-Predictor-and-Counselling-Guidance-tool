"""
KCET Rank Prediction Model Training Script

Generates synthetic training data and trains a Random Forest model
to predict KCET rank based on subject marks and board percentage.
"""

import numpy as np
import pandas as pd
import pickle
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score
from pathlib import Path

# Set random seed for reproducibility
np.random.seed(42)

def generate_training_data(n_samples=5000):
    """
    Generate synthetic KCET training data.
    
    Simulates realistic relationships between:
    - Subject marks (Physics, Chemistry, Math)
    - Board percentage
    - Resulting KCET rank
    """
    print(f"Generating {n_samples} synthetic training samples...")
    
    data = []
    
    for i in range(n_samples):
        # Generate marks with realistic distributions
        # Top scorers: 50-60, Good: 40-50, Average: 30-40, Below: 0-30
        
        # Create correlated marks (students good in one subject tend to be good in others)
        base_ability = np.random.beta(2, 5) * 60  # Skewed towards lower scores
        noise = np.random.normal(0, 5, 3)
        
        physics = np.clip(base_ability + noise[0], 0, 60)
        chemistry = np.clip(base_ability + noise[1], 0, 60)
        math = np.clip(base_ability + noise[2], 0, 60)
        
        # KCET score (out of 180)
        kcet_score = physics + chemistry + math
        
        # Board percentage (correlated with KCET but with variance)
        board_base = (kcet_score / 180) * 100
        board_noise = np.random.normal(0, 10)
        board_percentage = np.clip(board_base + board_noise, 40, 100)
        
        # Calculate rank using realistic formula
        # Better KCET score = better rank (lower number)
        # Board percentage has smaller impact
        
        # Base rank calculation (non-linear relationship)
        score_percentile = (180 - kcet_score) / 180  # 0 = top, 1 = bottom
        
        # Rank follows exponential distribution
        # Top scores get very good ranks, drops sharply
        base_rank = 1 + int(200000 * (score_percentile ** 2))
        
        # Board influence (10% weight)
        board_factor = 1 + ((85 - board_percentage) / 100) * 0.1
        
        # Add realistic noise
        noise_factor = np.random.uniform(0.9, 1.1)
        
        final_rank = int(base_rank * board_factor * noise_factor)
        final_rank = max(1, min(final_rank, 200000))  # Keep in realistic bounds
        
        data.append({
            'kcet_score': kcet_score,
            'board_percentage': board_percentage,
            'physics_marks': physics,
            'chemistry_marks': chemistry,
            'math_marks': math,
            'rank': final_rank
        })
    
    df = pd.DataFrame(data)
    
    print("\nTraining Data Statistics:")
    print(f"  KCET Score: {df['kcet_score'].mean():.1f} ± {df['kcet_score'].std():.1f}")
    print(f"  Board %: {df['board_percentage'].mean():.1f} ± {df['board_percentage'].std():.1f}")
    print(f"  Rank: {df['rank'].mean():.0f} ± {df['rank'].std():.0f}")
    print(f"  Rank Range: {df['rank'].min()} - {df['rank'].max()}")
    
    return df

def train_model(df):
    """
    Train Random Forest model for rank prediction.
    """
    print("\nTraining Random Forest model...")
    
    # Features and target
    X = df[['kcet_score', 'board_percentage', 'physics_marks', 'chemistry_marks', 'math_marks']]
    y = df['rank']
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    # Train model
    model = RandomForestRegressor(
        n_estimators=100,
        max_depth=15,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    )
    
    model.fit(X_train, y_train)
    
    # Evaluate
    train_pred = model.predict(X_train)
    test_pred = model.predict(X_test)
    
    train_mae = mean_absolute_error(y_train, train_pred)
    test_mae = mean_absolute_error(y_test, test_pred)
    train_r2 = r2_score(y_train, train_pred)
    test_r2 = r2_score(y_test, test_pred)
    
    print("\nModel Performance:")
    print(f"  Training MAE: {train_mae:.0f} ranks")
    print(f"  Testing MAE: {test_mae:.0f} ranks")
    print(f"  Training R²: {train_r2:.4f}")
    print(f"  Testing R²: {test_r2:.4f}")
    
    # Feature importance
    feature_names = X.columns
    importances = model.feature_importances_
    
    print("\nFeature Importance:")
    for name, importance in sorted(zip(feature_names, importances), key=lambda x: x[1], reverse=True):
        print(f"  {name}: {importance:.4f}")
    
    return model

def save_model(model, df):
    """
    Save trained model and training data.
    """
    # Create directory if needed
    Path("ml").mkdir(exist_ok=True)
    Path("data").mkdir(exist_ok=True)
    
    # Save model
    model_path = Path("ml/model.pkl")
    with open(model_path, "wb") as f:
        pickle.dump(model, f)
    print(f"\n✓ Model saved to {model_path}")
    
    # Save training data for reference
    data_path = Path("data/training_data.csv")
    df.to_csv(data_path, index=False)
    print(f"✓ Training data saved to {data_path}")

def test_predictions(model):
    """
    Test model with example predictions.
    """
    print("\n" + "="*60)
    print("Testing Predictions")
    print("="*60)
    
    test_cases = [
        {
            'name': 'Top Scorer',
            'physics': 58, 'chemistry': 59, 'math': 60,
            'board': 95.0
        },
        {
            'name': 'Good Performer',
            'physics': 48, 'chemistry': 50, 'math': 52,
            'board': 85.0
        },
        {
            'name': 'Average Student',
            'physics': 35, 'chemistry': 38, 'math': 40,
            'board': 70.0
        },
        {
            'name': 'Below Average',
            'physics': 20, 'chemistry': 22, 'math': 25,
            'board': 55.0
        }
    ]
    
    for case in test_cases:
        kcet_score = case['physics'] + case['chemistry'] + case['math']
        features = np.array([[
            kcet_score,
            case['board'],
            case['physics'],
            case['chemistry'],
            case['math']
        ]])
        
        predicted_rank = int(model.predict(features)[0])
        
        print(f"\n{case['name']}:")
        print(f"  Marks: P={case['physics']}, C={case['chemistry']}, M={case['math']}")
        print(f"  KCET Score: {kcet_score}/180 ({kcet_score/180*100:.1f}%)")
        print(f"  Board: {case['board']:.1f}%")
        print(f"  → Predicted Rank: {predicted_rank:,}")

def main():
    """
    Main training pipeline.
    """
    print("="*60)
    print("KCET Rank Predictor - Model Training")
    print("="*60)
    
    # Generate training data
    df = generate_training_data(n_samples=5000)
    
    # Train model
    model = train_model(df)
    
    # Save artifacts
    save_model(model, df)
    
    # Test predictions
    test_predictions(model)
    
    print("\n" + "="*60)
    print("✓ Training Complete!")
    print("="*60)
    print("\nNext steps:")
    print("  1. Start the API: uvicorn app:app --reload")
    print("  2. Open frontend: python -m http.server 8080")
    print("  3. Visit: http://localhost:8080")

if __name__ == "__main__":
    main()