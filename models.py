from datetime import datetime, timezone

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def utcnow():
    return datetime.now(timezone.utc)


class Objection(db.Model):
    __tablename__ = "objections"

    id = db.Column(db.Integer, primary_key=True)
    category = db.Column(db.String(64), nullable=False)
    customer_quote = db.Column(db.Text, nullable=False)
    context = db.Column(db.Text, nullable=False)
    coaching_notes = db.Column(db.Text, nullable=False)
    source = db.Column(db.String(128), nullable=False)


class Attempt(db.Model):
    __tablename__ = "attempts"

    id = db.Column(db.Integer, primary_key=True)
    rep_name = db.Column(db.String(128), nullable=False)
    objection_order = db.Column(db.JSON, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow)

    responses = db.relationship("Response", backref="attempt", lazy=True)


class Response(db.Model):
    __tablename__ = "responses"

    id = db.Column(db.Integer, primary_key=True)
    attempt_id = db.Column(db.Integer, db.ForeignKey("attempts.id"), nullable=False)
    objection_id = db.Column(db.Integer, db.ForeignKey("objections.id"), nullable=False)
    answer_text = db.Column(db.Text, nullable=False)
    score = db.Column(db.Integer, nullable=False)
    strengths = db.Column(db.Text, nullable=False)
    improvements = db.Column(db.Text, nullable=False)
    feedback = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow)

    objection = db.relationship("Objection")
