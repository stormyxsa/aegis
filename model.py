import pandas as pd
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import pickle

# 1. load the dataset
# make sure the file is  in the same folder as the script
df = pd.read_csv('uci-ml-phishing-dataset.csv')

# 2. prep the data
# we drop 'id' (just a counter) and 'Result' (the answer)
X = df.drop(['id', 'Result'], axis=1)
# Map result: -1 (phish) -> 0, 1 (legit) -> 1 (XGBoost likes 0 and 1)
y = df['Result'].apply(lambda x: 1 if x ==1 else 0)

# 3. Train/Test Split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 4. Train the XGBoost classifier
print("Training the Phising Detection Brain...")
model = xgb.XGBClassifier(n_estimators=100, max_depth=6, learning_raye=0.1)
model.fit(X_train, y_train)

# 5. check accuracy
y_pred = model.predict(X_test)
print(f" Model Accuracy: {accuracy_score(y_test, y_pred)*100:.2f}%")

# 6. save the model for api
with open('phish_model.pkl', 'wb') as f:
    pickle.dump(model, f)
print("Model saved to phish_model.pkl")

# 7. ADVERSARIAL ANALYSIS: What does the model care about most?
import matplotlib.pyplot as plt
xgb.plot_importance(model, max_num_features=10)
plt.show()