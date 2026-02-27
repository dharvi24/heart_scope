import numpy as np
import pandas as pd
import pickle

# ==============================
# Utility functions
# ==============================

def standardize(X):
    mean = np.mean(X, axis=0)
    std = np.std(X, axis=0)
    X_std = (X - mean) / std
    return X_std, mean, std

def add_bias(X):
    return np.c_[np.ones((X.shape[0], 1)), X]

def sigmoid(z):
    return 1 / (1 + np.exp(-z))

def polynomial_features(X, degree):
    X_poly = X.copy()
    for d in range(2, degree + 1):
        X_poly = np.c_[X_poly, X ** d]
    return X_poly

# ==============================
# Load Dataset
# ==============================

X_train = pd.read_csv("X_train_final.csv").values
y_train = pd.read_csv("y_train_final.csv").values.reshape(-1, 1)

print("X_train shape:", X_train.shape)
print("y_train shape:", y_train.shape)

# ==============================
# Preprocessing
# ==============================

X_train, mean, std = standardize(X_train)

POLY_DEGREE = 1   # change if needed
X_train = polynomial_features(X_train, POLY_DEGREE)
X_train = add_bias(X_train)

# ==============================
# Logistic Regression Training
# ==============================

learning_rate = 0.01
epochs = 1000

weights = np.zeros((X_train.shape[1], 1))

for epoch in range(epochs):
    z = X_train @ weights
    predictions = sigmoid(z)

    error = predictions - y_train
    gradients = (X_train.T @ error) / len(y_train)

    weights -= learning_rate * gradients

    if epoch % 100 == 0:
        loss = -np.mean(
            y_train * np.log(predictions + 1e-9) +
            (1 - y_train) * np.log(1 - predictions + 1e-9)
        )
        print(f"Epoch {epoch}, Loss: {loss:.4f}")

print("✅ Training completed")

# ==============================
# Save Model & Scaler Separately
# ==============================

model_data = {
    "weights": weights,
    "poly_degree": POLY_DEGREE
}

with open("logistic_model.pkl", "wb") as f:
    pickle.dump(model_data, f)

with open("scaler.pkl", "wb") as f:
    pickle.dump({"mean": mean, "std": std}, f)

print("✅ logistic_model.pkl saved")
print("✅ scaler.pkl saved")
