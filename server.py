"""A tiny, local-only web server for the Mia lookbook."""

import json
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import unquote, urlparse


APP_FOLDER = Path(__file__).parent
DATA_FILE = APP_FOLDER / "mia_data.json"
STYLE_OPTIONS = {
    "Quiet classics",
    "Romantic",
    "Streetwear",
    "Vintage finds",
    "Artful layers",
    "A little bit of everything",
}
LOOK_IDS = {
    "soft-structure",
    "after-hours",
    "sunny-side",
    "color-story",
    "weekend-uniform",
    "little-rituals",
}
THEMES = {"editorial", "botanical", "ink", "citrus"}


def load_data():
    """Load saved app data, or start with an empty lookbook."""
    if not DATA_FILE.exists():
        return {
            "profile": None,
            "saved": [],
            "boards": [],
            "messages": [],
            "theme": "editorial",
        }

    with DATA_FILE.open(encoding="utf-8") as file:
        saved_data = json.load(file)
    saved_data.setdefault("theme", "editorial")
    return saved_data


def save_data():
    """Write the current app data as readable JSON."""
    with DATA_FILE.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)


data = load_data()


class MiaHandler(SimpleHTTPRequestHandler):
    """Serve the page and a few small JSON API routes."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(APP_FOLDER), **kwargs)

    def do_GET(self):
        """Return saved app data, or serve a page from this folder."""
        path = urlparse(self.path).path
        if path == "/api/state":
            self.send_json(200, data)
        elif Path(unquote(path)).name == DATA_FILE.name:
            self.send_json(404, {"error": "That file is private app data."})
        elif path.startswith("/api/"):
            self.send_json(404, {"error": "That API route does not exist."})
        else:
            if path == "/":
                self.path = "/home.html"
            super().do_GET()

    def do_POST(self):
        """Read a JSON request and update one part of the lookbook."""
        path = urlparse(self.path).path
        if not path.startswith("/api/"):
            self.send_json(404, {"error": "That API route does not exist."})
            return

        try:
            content_length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self.send_json(400, {"error": "The request size was invalid."})
            return

        if content_length > 10_000:
            self.send_json(413, {"error": "That request is too large."})
            return

        try:
            request_data = json.loads(self.rfile.read(content_length))
        except (json.JSONDecodeError, UnicodeDecodeError):
            self.send_json(400, {"error": "Send the request as JSON."})
            return

        if not isinstance(request_data, dict):
            self.send_json(400, {"error": "The JSON body must be an object."})
            return

        error = self.update_data(path, request_data)
        if error:
            self.send_json(400, {"error": error})
            return

        try:
            save_data()
        except OSError:
            self.send_json(500, {"error": "Could not save changes to mia_data.json."})
            return

        self.send_json(200, data)

    def update_data(self, path, request_data):
        """Validate one action, then update the in-memory app data."""
        if path == "/api/profile":
            name = request_data.get("name")
            styles = request_data.get("styles", [])
            note = request_data.get("note", "")

            if not isinstance(name, str) or not name.strip() or len(name) > 80:
                return "Add a name of 1 to 80 characters."
            if not isinstance(styles, list) or any(
                not isinstance(style, str) or style not in STYLE_OPTIONS
                for style in styles
            ):
                return "Choose styles from the options on the page."
            if not isinstance(note, str) or len(note) > 300:
                return "Keep your style note under 300 characters."

            data["profile"] = {
                "name": name.strip(),
                "styles": styles,
                "note": note.strip(),
            }
        elif path == "/api/theme":
            theme = request_data.get("theme")
            if not isinstance(theme, str) or theme not in THEMES:
                return "Choose one of the available themes."
            data["theme"] = theme
        elif path == "/api/saved/toggle":
            look_id = request_data.get("id")
            if not isinstance(look_id, str) or look_id not in LOOK_IDS:
                return "That look is not in the inspiration edit."
            if look_id in data["saved"]:
                data["saved"].remove(look_id)
            else:
                data["saved"].append(look_id)
        elif path == "/api/boards":
            name = request_data.get("name")
            if not isinstance(name, str) or not name.strip() or len(name) > 60:
                return "Give your collection a name of 1 to 60 characters."
            data["boards"].append(name.strip())
        elif path == "/api/messages":
            message = request_data.get("text")
            if not isinstance(message, str) or not message.strip() or len(message) > 1000:
                return "Write a message of 1 to 1000 characters."
            data["messages"].append(message.strip())
        else:
            return "That API route does not exist."

        return None

    def send_json(self, status, payload):
        """Send a JSON response that the page can read with fetch()."""
        response = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()
        self.wfile.write(response)


if __name__ == "__main__":
    address = ("127.0.0.1", 8000)
    print(f"Mia is ready at http://{address[0]}:{address[1]}")
    print("Press Ctrl+C to stop the server.")
    HTTPServer(address, MiaHandler).serve_forever()
