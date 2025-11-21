from flask import Flask, render_template, request
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

app = Flask(__name__)


# LOAD DATA & TRAIN MODEL
df = pd.read_csv("ipo_data.csv")

X = df.drop(columns=["company_name", "listing_gain_pct", "result_label"])
y = df["result_label"]

X = pd.get_dummies(X, columns=["sector"], drop_first=True)
feature_columns = X.columns

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.3, random_state=42
)

model = RandomForestClassifier(n_estimators=200, random_state=42)
model.fit(X_train, y_train)

y_pred = model.predict(X_test)
accuracy = round(accuracy_score(y_test, y_pred), 3)

total_samples = len(df)
profit_count = int(df["result_label"].sum())
profit_pct = round((profit_count / total_samples) * 100, 1)

# Feature importance
importances = model.feature_importances_
fi_pairs = sorted(
    zip(feature_columns, importances), key=lambda x: x[1], reverse=True
)

top_fi = fi_pairs[:7]
fi_labels = [x[0] for x in top_fi]
fi_values = [round(float(x[1]), 4) for x in top_fi]



# PREDICTION:
def make_prediction(sector, company_age, issue_size_cr, gmp_rs,
                    sub_retail, sub_qib, sub_hni):

    new_ipo = pd.DataFrame({
        "company_age": [company_age],
        "issue_size_cr": [issue_size_cr],
        "gmp_rs": [gmp_rs],
        "sub_retail": [sub_retail],
        "sub_qib": [sub_qib],
        "sub_hni": [sub_hni],
        "sector": [sector]
    })

    new_ipo = pd.get_dummies(new_ipo, columns=["sector"], drop_first=True)
    new_ipo = new_ipo.reindex(columns=feature_columns, fill_value=0)

    proba = model.predict_proba(new_ipo)[0]
    predicted_label = int(np.argmax(proba))

    return {
        "label": predicted_label,
        "prob_loss": round(float(proba[0]), 3),
        "prob_profit": round(float(proba[1]), 3),
        "result_text": "PROFIT Expected" if predicted_label == 1 else "LOSS Expected"
    }



# MAIN PAGE
@app.route("/", methods=["GET", "POST"])
def index():
    prediction_result = None

    if request.method == "POST":
        prediction_result = make_prediction(
            sector=request.form.get("sector"),
            company_age=float(request.form.get("company_age")),
            issue_size_cr=float(request.form.get("issue_size_cr")),
            gmp_rs=float(request.form.get("gmp_rs")),
            sub_retail=float(request.form.get("sub_retail")),
            sub_qib=float(request.form.get("sub_qib")),
            sub_hni=float(request.form.get("sub_hni"))
        )

        prediction_result["company_name"] = request.form.get("company_name")
        prediction_result["sector"] = request.form.get("sector")

    metrics = {
        "accuracy": accuracy,
        "total_samples": total_samples,
        "profit_pct": profit_pct,
    }

    return render_template(
        "index.html",
        prediction=prediction_result,
        metrics=metrics,
        fi_labels=fi_labels,
        fi_values=fi_values
    )


if __name__ == "__main__":
    app.run(debug=True)