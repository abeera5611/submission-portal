import json, os
from flask import Flask, request, render_template
from validators import validate

def create_app(data_dir=None):
    app = Flask(__name__)
    data_dir = data_dir or os.getenv("DATA_DIR", "data")
    os.makedirs(data_dir, exist_ok=True)
    data_file = os.path.join(data_dir, "submissions.json")

    def load():
        if not os.path.exists(data_file):
            return []
        with open(data_file, encoding="utf-8") as f:
            return json.load(f)

    @app.route("/", methods=["GET", "POST"])
    def index():
        errors = []
        if request.method == "POST":
            form = {k: request.form.get(k, "").strip() for k in ("name", "reg_no", "title", "url")}
            errors = validate(form)
            if not errors:
                items = load()
                items.append(form)
                with open(data_file, "w", encoding="utf-8") as f:
                    json.dump(items, f)
        return render_template("index.html", errors=errors, submissions=load())

    return app

if __name__ == "__main__":
    create_app().run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
