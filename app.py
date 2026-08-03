import os
import random

from dotenv import load_dotenv
from flask import Flask, abort, redirect, render_template, request, url_for

load_dotenv()

from coaching import grade_response
from models import Attempt, Objection, Response, db
from seed_data import OBJECTIONS


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-key")

    db_url = os.environ.get("DATABASE_URL", "sqlite:///local.db")
    if db_url.startswith("postgres://"):
        db_url = db_url.replace("postgres://", "postgresql://", 1)
    app.config["SQLALCHEMY_DATABASE_URI"] = db_url
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {"pool_pre_ping": True}

    db.init_app(app)

    with app.app_context():
        db.create_all()
        _seed_objections_if_empty()

    register_routes(app)
    return app


# Identity headers injected by common authenticating proxies, most human-readable
# first. Set IDENTITY_HEADER to pin a single header once you've confirmed which one
# your proxy actually sends (see /headers).
IDENTITY_HEADERS = (
    "x-forwarded-preferred-username",
    "x-forwarded-user",
    "x-forwarded-email",
    "cf-access-authenticated-user-email",
    "x-goog-authenticated-user-email",
    "x-ms-client-principal-name",
    "tailscale-user-login",
)


def current_user():
    """Username injected by the auth proxy; '' when running locally.

    Only trustworthy because the app is reachable exclusively through the proxy —
    use it for attribution and display, never for authorization.
    """
    pinned = os.environ.get("IDENTITY_HEADER", "").strip()
    candidates = (pinned,) if pinned else IDENTITY_HEADERS

    for header in candidates:
        value = request.headers.get(header, "").strip()
        if value:
            # Google IAP prefixes the address, e.g. "accounts.google.com:jane@x.com"
            return value.split(":", 1)[1] if value.startswith("accounts.google.com:") else value
    return ""


def _seed_objections_if_empty():
    if Objection.query.count() > 0:
        return
    for entry in OBJECTIONS:
        db.session.add(Objection(**entry))
    db.session.commit()


def register_routes(app):
    @app.context_processor
    def inject_current_user():
        return {"current_user": current_user()}

    if os.environ.get("DEBUG_HEADERS"):
        # Temporary: confirm which identity header the proxy sends, then unset
        # DEBUG_HEADERS. It leaks internal headers, including forwarded auth tokens.
        @app.route("/headers")
        def headers():
            return dict(request.headers)

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/start", methods=["POST"])
    def start():
        rep_name = current_user()
        objection_ids = [o.id for o in Objection.query.all()]
        random.shuffle(objection_ids)
        attempt = Attempt(rep_name=rep_name, objection_order=objection_ids)
        db.session.add(attempt)
        db.session.commit()
        return redirect(url_for("quiz", attempt_id=attempt.id))

    @app.route("/quiz/<int:attempt_id>")
    def quiz(attempt_id):
        attempt = Attempt.query.get_or_404(attempt_id)
        answered_count = Response.query.filter_by(attempt_id=attempt.id).count()
        order = attempt.objection_order

        if answered_count >= len(order):
            return redirect(url_for("results", attempt_id=attempt.id))

        objection_id = order[answered_count]
        objection = Objection.query.get_or_404(objection_id)
        return render_template(
            "quiz.html",
            attempt=attempt,
            objection=objection,
            question_number=answered_count + 1,
            total_questions=len(order),
        )

    @app.route("/quiz/<int:attempt_id>/answer", methods=["POST"])
    def answer(attempt_id):
        attempt = Attempt.query.get_or_404(attempt_id)
        objection_id = request.form.get("objection_id", type=int)
        answer_text = request.form.get("answer_text", "").strip()

        objection = Objection.query.get_or_404(objection_id)
        if not answer_text:
            abort(400, "Answer cannot be empty")

        result = grade_response(
            {
                "category": objection.category,
                "context": objection.context,
                "customer_quote": objection.customer_quote,
                "coaching_notes": objection.coaching_notes,
            },
            answer_text,
        )

        response = Response(
            attempt_id=attempt.id,
            objection_id=objection.id,
            answer_text=answer_text,
            score=result["score"],
            strengths=result["strengths"],
            improvements=result["improvements"],
            feedback=result["feedback"],
        )
        db.session.add(response)
        db.session.commit()

        answered_count = Response.query.filter_by(attempt_id=attempt.id).count()
        is_last = answered_count >= len(attempt.objection_order)

        return render_template(
            "feedback.html",
            attempt=attempt,
            objection=objection,
            response=response,
            question_number=answered_count,
            total_questions=len(attempt.objection_order),
            is_last=is_last,
        )

    @app.route("/results/<int:attempt_id>")
    def results(attempt_id):
        attempt = Attempt.query.get_or_404(attempt_id)
        responses = (
            Response.query.filter_by(attempt_id=attempt.id)
            .order_by(Response.created_at)
            .all()
        )
        if not responses:
            return redirect(url_for("quiz", attempt_id=attempt.id))

        avg_score = sum(r.score for r in responses) / len(responses)
        return render_template(
            "results.html", attempt=attempt, responses=responses, avg_score=avg_score
        )


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, port=int(os.environ.get("PORT", 5000)))
