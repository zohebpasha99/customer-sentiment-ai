
import os
import json
import logging
import joblib

from flask import (
    Flask,
    request,
    jsonify,
    render_template,
    redirect,
    url_for
)

from database import (
    initialize_database,
    save_review,
    get_all_reviews,
    get_dashboard_stats,
    delete_review
)


# ==========================================
# APPLICATION CONFIGURATION
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_PATH = os.path.join(
    BASE_DIR, "models", "sentiment_model.pkl"
)

METRICS_PATH = os.path.join(
    BASE_DIR, "models", "metrics.json"
)

NEUTRAL_THRESHOLD = 0.60

app = Flask(
    __name__,
    template_folder="templates",
    static_folder="static"
)

app.config["JSON_SORT_KEYS"] = False

logging.basicConfig(level=logging.INFO)


# ==========================================
# LOAD TRAINED AI MODEL
# ==========================================

if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(
        "AI model not found. Run python train_model.py first."
    )

model = joblib.load(MODEL_PATH)

if not hasattr(model, "predict_proba"):
    raise RuntimeError(
        "Loaded model does not support probability predictions."
    )

app.logger.info("AI model loaded successfully.")


# ==========================================
# LOAD MODEL METRICS
# ==========================================

model_metrics = {}

if os.path.exists(METRICS_PATH):
    with open(METRICS_PATH, "r") as file:
        model_metrics = json.load(file)

app.logger.info("Model metrics loaded.")


# ==========================================
# INITIALIZE DATABASE
# ==========================================

initialize_database()


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def create_error(message, status_code=400):
    return jsonify({
        "success": False,
        "error": message
    }), status_code


def get_sentiment_prediction(review):

    probabilities = model.predict_proba([review])[0]

    classes = [int(label) for label in model.classes_]

    scores = {
        label: float(score)
        for label, score in zip(classes, probabilities)
    }

    positive_score = scores.get(1, 0.0) * 100
    negative_score = scores.get(0, 0.0) * 100

    predicted_class = int(
        model.classes_[probabilities.argmax()]
    )

    confidence = max(probabilities) * 100

    if confidence < NEUTRAL_THRESHOLD * 100:
        sentiment = "Neutral"

    elif predicted_class == 1:
        sentiment = "Positive"

    else:
        sentiment = "Negative"

    return {
        "sentiment": sentiment,
        "confidence": round(float(confidence), 2),
        "positive_score": round(float(positive_score), 2),
        "negative_score": round(float(negative_score), 2)
    }


# ==========================================
# FRONTEND ROUTES
# ==========================================

@app.route("/")
def home():
    return redirect(url_for("dashboard_page"))


@app.route("/dashboard")
def dashboard_page():
    return render_template("dashboard.html")


@app.route("/analyze")
def analyze_page():
    return render_template("analyze.html")


@app.route("/history")
def history_page():
    return render_template("history.html")


@app.route("/analytics")
def analytics_page():
    return render_template("analytics.html")


@app.route("/reports")
def reports_page():
    return render_template("reports.html")


# ==========================================
# HEALTH CHECK API
# ==========================================

@app.route("/api/health", methods=["GET"])
def health():

    return jsonify({
        "success": True,
        "status": "healthy",
        "model_loaded": model is not None,
        "database": "initialized"
    })


# ==========================================
# MODEL INFORMATION API
# ==========================================

@app.route("/api/model-info", methods=["GET"])
def model_info():

    return jsonify({
        "success": True,
        "algorithm": "Logistic Regression",
        "feature_extraction": "TF-IDF",
        "metrics": model_metrics
    })


# ==========================================
# AI SENTIMENT ANALYSIS API
# ==========================================

@app.route("/api/analyze", methods=["POST"])
def analyze_review():

    try:

        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return create_error(
                "Please send review data in JSON format."
            )

        review = data.get("review", "")

        if not isinstance(review, str):
            return create_error(
                "Review must be text."
            )

        review = review.strip()

        if not review:
            return create_error(
                "Please enter a customer review."
            )

        if len(review) > 10000:
            return create_error(
                "Review must not exceed 10,000 characters."
            )

        # Run trained AI model
        prediction = get_sentiment_prediction(review)

        # Save prediction in SQLite
        review_id = save_review(
            review,
            prediction["sentiment"],
            prediction["confidence"],
            prediction["positive_score"],
            prediction["negative_score"]
        )

        return jsonify({
            "success": True,
            "message": "Review analyzed successfully.",
            "result": {
                "id": review_id,
                "review": review,
                **prediction
            }
        })

    except Exception:

        app.logger.exception(
            "Sentiment prediction failed."
        )

        return create_error(
            "Unable to analyze review. Check server logs.",
            500
        )


# ==========================================
# REVIEW HISTORY API
# ==========================================

@app.route("/api/reviews", methods=["GET"])
def reviews():

    try:

        records = get_all_reviews()

        return jsonify({
            "success": True,
            "total": len(records),
            "reviews": records
        })

    except Exception:

        app.logger.exception(
            "Unable to retrieve review history."
        )

        return create_error(
            "Unable to retrieve reviews.",
            500
        )


# ==========================================
# DASHBOARD STATISTICS API
# ==========================================

@app.route("/api/dashboard", methods=["GET"])
def dashboard():

    try:

        stats = get_dashboard_stats()

        return jsonify({
            "success": True,
            "data": stats
        })

    except Exception:

        app.logger.exception(
            "Dashboard statistics failed."
        )

        return create_error(
            "Unable to load dashboard statistics.",
            500
        )


# ==========================================
# DELETE REVIEW API
# ==========================================

@app.route(
    "/api/reviews/<int:review_id>",
    methods=["DELETE"]
)
def remove_review(review_id):

    try:

        deleted = delete_review(review_id)

        if not deleted:
            return create_error(
                "Review not found.",
                404
            )

        return jsonify({
            "success": True,
            "message": "Review deleted successfully."
        })

    except Exception:

        app.logger.exception(
            "Review deletion failed."
        )

        return create_error(
            "Unable to delete review.",
            500
        )


# ==========================================
# ERROR HANDLERS
# ==========================================

@app.errorhandler(404)
def page_not_found(error):

    if request.path.startswith("/api/"):
        return create_error("API endpoint not found.", 404)

    return "Page not found.", 404


@app.errorhandler(500)
def internal_server_error(error):

    return jsonify({
        "success": False,
        "error": "Internal server error."
    }), 500


# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    print("\n======================================")
    print(" CUSTOMER SENTIMENT ANALYSIS AI")
    print("======================================")
    print("AI Model: Loaded")
    print("Database: Initialized")
    print("Frontend: Ready")
    print("Server: http://127.0.0.1:5000")
    print("======================================\n")

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True,
        use_reloader=False
    )
