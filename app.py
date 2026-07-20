from flask import Flask, render_template, request, jsonify

import config
from engine import SearchEngine

app = Flask(__name__)
engine = SearchEngine()


@app.route("/")
def index():
    return render_template("index.html", demo_mode=config.DEMO_MODE)


@app.route("/api/search")
def api_search():
    query = request.args.get("q", "").strip()
    if not query:
        return jsonify({"error": "Tapez un produit a rechercher."}), 400

    results = engine.search(query)
    cheapest = results[0]["price"] if results else None
    stores = sorted({r["store"] for r in results})

    return jsonify({
        "query": query,
        "count": len(results),
        "cheapest_price": cheapest,
        "stores_searched": stores,
        "results": results,
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)
