import os
import json
from flask import Flask, request, jsonify, send_from_directory
from .core.utils import get_field


def create_app(loader, matcher, track_missing=False):
    app = Flask(__name__)
    tracked_queries = set()

    def track_missing_query(query):
        if not track_missing or query in tracked_queries:
            return
        tracked_queries.add(query)

        missing_data = []
        if os.path.exists(loader.missing_file):
            try:
                with open(loader.missing_file, "r") as f:
                    missing_data = json.load(f)
            except:
                pass

        missing_data.append(
            {
                "Number": "",
                "Title": query,
                "Author(s)": "",
                "Publication Date": "",
                "Notes": "Auto-generated template",
                "_original_query": query,
            }
        )
        with open(loader.missing_file, "w") as f:
            json.dump(missing_data, f, indent=4)

    @app.route("/search", methods=["GET"])
    def search():
        query = request.args.get("query")
        if not query:
            return jsonify({"error": "No query provided"}), 400

        matches = matcher.find_matches(query)
        base_url = request.host_url.rstrip("/")

        if not matches:
            track_missing_query(query)

        formatted = []
        for m in matches:
            cover_file = matcher.get_cover_filename(m, query)
            source = m.get("_source")

            description = get_field(m, "description")
            if description:
                description = f"{description}\n\nSource: {source}"
            else:
                description = f"Source: {source}"

            formatted.append(
                {
                    "title": get_field(m, "title"),
                    "author": get_field(m, "author"),
                    "publisher": source,
                    "publishedYear": get_field(m, "year"),
                    "description": description,
                    "cover": f"{base_url}/images/{cover_file}" if cover_file else None,
                    "genres": [source],
                    "series": [{"series": source, "sequence": get_field(m, "number")}],
                }
            )

        return jsonify({"matches": formatted})

    @app.route("/images/<path:filename>")
    def serve_image(filename):
        return send_from_directory(loader.images_dir, filename)

    return app
