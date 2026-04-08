import pandas as pd
import numpy as np
import pickle
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

# --- CONFIGURATION ---
DATA_FILE = 'dataset.csv'
MODEL_FILE = 'gesture_model.pkl'

def augment_data(X, y, factor=2, noise_level=0.01):
    """
    Synthetic Data Augmentation:
    Duplicating data with small random noise to simulate hand tremors/different distances.
    """
    X_aug = [X]
    y_aug = [y]
    
    for _ in range(factor - 1):
        noise = np.random.normal(0, noise_level, X.shape)
        X_aug.append(X + noise)
        y_aug.append(y)
    
    return np.vstack(X_aug), np.hstack(y_aug)

# 1. Load Data
if not pd.io.common.file_exists(DATA_FILE):
    print(f"ERROR: {DATA_FILE} not found. Please run collect_data.py first!")
    exit()

print("Loading dataset...")
df = pd.read_csv(DATA_FILE, header=None)
X = df.iloc[:, :-1].values
y = df.iloc[:, -1].values.astype(int)

# 2. Augmentation (Makes the AI much more 'forgiving' to hand movement)
print(f"Original samples: {len(X)}")
X, y = augment_data(X, y, factor=3, noise_level=0.005)
print(f"DONE: Augmented samples: {len(X)}")

# 3. Split Data
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.15, random_state=42, stratify=y
)

# 4. Building the AI Pipeline
# We use a robust RandomForest with 500 trees for maximum precision
print("🚀 Training AI Model (AI Mouse Pro Engine)...")
model_pipeline = Pipeline([
    ('scaler', StandardScaler()),
    ('classifier', RandomForestClassifier(
        n_estimators=500,
        max_depth=25,
        min_samples_split=2,
        min_samples_leaf=1,
        max_features='sqrt',
        bootstrap=True,
        n_jobs=-1,
        random_state=42,
        verbose=0
    ))
])

model_pipeline.fit(X_train, y_train)

# 5. Evaluation
y_pred = model_pipeline.predict(X_test)
acc = accuracy_score(y_test, y_pred)

print("\n" + "="*40)
print(f"🏆 MODEL ACCURACY: {acc*100:.2f}%")
print("="*40)
print("\nClassification Report:")
print(classification_report(y_test, y_pred))

# 6. Save Model
with open(MODEL_FILE, 'wb') as f:
    pickle.dump(model_pipeline, f)

print(f"\n💾 Model successfully exported to '{MODEL_FILE}'")
print("✅ You are now ready to run ai_mouse.py!")