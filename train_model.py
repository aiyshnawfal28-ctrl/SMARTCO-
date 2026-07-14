# ==============================================================
# train_model.py
# Goal: predict how many units of each item will sell on a given
#       day of the week, then use those predictions to figure out
#       which item is likely to sell the MOST on any given day.
# ==============================================================

import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score

# --------------------------------------------------------------
# STEP 1: Load the data
# --------------------------------------------------------------
# pandas reads the CSV into a "DataFrame" — think of it as a
# spreadsheet living inside Python, with rows and columns.
df = pd.read_csv("sales_data.csv")

# Make sure Date is treated as an actual date, not just text.
# This lets us pull extra info out of it, like the month.
df["Date"] = pd.to_datetime(df["Date"])
df["Month"] = df["Date"].dt.month

print("Loaded", len(df), "rows")
print(df.head())

# --------------------------------------------------------------
# STEP 2: Decide on FEATURES (inputs) and TARGET (output)
# --------------------------------------------------------------
# A model learns a relationship: features -> target
#
# TARGET  = Sales          (the number we want to predict)
# FEATURES = Item, Day, Month
#            (things we know in advance, before the day happens,
#             that might explain why sales go up or down)
#
# We do NOT feed in "Date" directly — a raw date like 2026-07-09
# is just a unique label the model can't generalize from. "Day"
# (Monday/Tuesday/...) and "Month" are more useful and repeatable.

target = df["Sales"]

# --------------------------------------------------------------
# STEP 3: Turn text into numbers (One-Hot Encoding)
# --------------------------------------------------------------
# Models only understand numbers, not words like "milo" or
# "Thursday". pd.get_dummies() converts each category into its
# own 0/1 column. Example:
#
#   Item        ->  Item_milo  Item_roti  Item_aiskrim  Item_Macaroni
#   "milo"      ->      1          0            0             0
#   "roti"      ->      0          1            0             0
#
# This is called "one-hot encoding" — only one column is "hot" (1)
# per row, the rest are 0.
features = pd.get_dummies(df[["Item", "Day", "Month"]],
                           columns=["Item", "Day"])

print("\nFeature columns created:")
print(list(features.columns))

# --------------------------------------------------------------
# STEP 4: Split into training data and test data
# --------------------------------------------------------------
# We don't let the model see ALL the data during training.
# We hide 20% of it (the "test set") so we can later check
# whether the model actually learned something useful, or just
# memorized the training rows.
#
# random_state=42 just makes the split reproducible — same split
# every time you run this script.
X_train, X_test, y_train, y_test = train_test_split(
    features, target, test_size=0.2, random_state=42
)

print(f"\nTraining rows: {len(X_train)}   Test rows: {len(X_test)}")

# --------------------------------------------------------------
# STEP 5: Train the model
# --------------------------------------------------------------
# RandomForestRegressor builds many "decision trees" (think of
# each tree as a flowchart of yes/no questions like
# "Is it Saturday? -> Is it aiskrim? -> predict ~38") and averages
# their answers together. Averaging many trees makes the model
# more stable and less likely to overreact to noise/outliers than
# a single tree would.
#
# n_estimators = how many trees to build (more = smoother, slower)
model = RandomForestRegressor(n_estimators=300, random_state=42)
model.fit(X_train, y_train)   # this line is the actual "learning"

# --------------------------------------------------------------
# STEP 6: Check how good the model is
# --------------------------------------------------------------
predictions = model.predict(X_test)

mae = mean_absolute_error(y_test, predictions)
r2 = r2_score(y_test, predictions)

print(f"\nMean Absolute Error: {mae:.2f} units")
print(f"R^2 score: {r2:.2f}  (1.0 = perfect, 0 = no better than guessing the average)")

# MAE tells you, on average, how far off the model's guesses are
# from the real sales number, in actual units sold.
# R^2 tells you how much of the up-and-down pattern in sales the
# model is capturing overall.

# --------------------------------------------------------------
# STEP 7: Use the model to predict a full future day
# --------------------------------------------------------------
def predict_day(day_name, month, items=None):
    """
    Predict sales for every item on a given day of the week + month,
    and return them sorted from best-seller to worst-seller.
    """
    if items is None:
        items = df["Item"].unique()

    rows = pd.DataFrame({
        "Item": items,
        "Day": day_name,
        "Month": month,
    })
    rows_encoded = pd.get_dummies(rows, columns=["Item", "Day"])

    # The model expects EXACTLY the same columns it was trained on,
    # in the same order. reindex() adds any missing columns as 0
    # (e.g. if "Day_Monday" wasn't in this small batch) and matches
    # the training column order.
    rows_encoded = rows_encoded.reindex(columns=features.columns, fill_value=0)

    preds = model.predict(rows_encoded)
    preds = preds.round().astype(int)
    result = pd.DataFrame({"Item": items, "Predicted_Sales": preds})
    return result.sort_values("Predicted_Sales", ascending=False).reset_index(drop=True)

joblib.dump(model, "sales_model.pkl")
joblib.dump(features.columns, "model_columns.pkl")

