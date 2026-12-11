from datetime import datetime

from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///ads.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


class Ad(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)
    owner = db.Column(db.String(50), nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "created_at": self.created_at.isoformat(),
            "owner": self.owner,
        }


with app.app_context():
    db.create_all()


@app.route("/ads", methods=["GET"])
def get_all_ads():
    all_ads = Ad.query.all()
    return jsonify([ad.to_dict() for ad in all_ads])


@app.route("/ads", methods=["POST"])
def create_ad():
    data = request.get_json()
    if (
        not data
        or "title" not in data
        or "description" not in data
        or "owner" not in data
    ):
        return jsonify({"error": "Invalid data, need (title, description, owner)"}), 400

    new_ad = Ad(
        title=data["title"], description=data["description"], owner=data["owner"]
    )

    db.session.add(new_ad)
    db.session.commit()
    return jsonify(new_ad.to_dict()), 201


@app.route("/ads/<int:ad_id>", methods=["DELETE"])
def delete_ad(ad_id):
    ad = Ad.query.get(ad_id)
    if ad is None:
        return jsonify({"error": "not found"}), 404
    db.session.delete(ad)
    db.session.commit()
    return jsonify({"message": f"Advertisement with ID {ad_id} deleted"}), 200


@app.route("/ads/<int:ad_id>", methods=["PUT"])
def update_ad(ad_id):
    ad = Ad.query.get(ad_id)
    if ad is None:
        return jsonify({"error": "not found"}), 404
    data = request.get_json()
    if not data:
        return jsonify({"error": "no data to update"}), 400
    if "title" in data:
        ad.title = data["title"]
    if "description" in data:
        ad.description = data["description"]
    if "owner" in data:
        ad.owner = data["owner"]
    db.session.commit()
    return jsonify(ad.to_dict()), 200


if __name__ == "__main__":
    app.run(debug=True)
