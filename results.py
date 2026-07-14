import joblib
import pandas as pd

model = joblib.load("sales_model.pkl")
train_columns = joblib.load("model_columns.pkl")

def predict_day(day_name, month, items):
    rows = pd.DataFrame({"Item": items, "Day": day_name, "Month": month})
    rows_encoded = pd.get_dummies(rows, columns=["Item", "Day"])
    rows_encoded = rows_encoded.reindex(columns=train_columns, fill_value=0)
    preds = model.predict(rows_encoded).round().astype(int)
    result = pd.DataFrame({"Item": items, "Predicted_Sales": preds})
    return result.sort_values("Predicted_Sales", ascending=False).reset_index(drop=True)

days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
items = ["milo", "roti", "aiskrim", "Macaroni"]

for day in days:
    print(f"\nPredicted sales for {day} in July:")
    print(predict_day(day, 7, items))