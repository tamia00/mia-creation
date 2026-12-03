# Mia lookbook

A small, local web app for practicing Python, HTML, and JavaScript. It uses
only Python's standard library — no packages to install.

Use the page-header menu to switch between Warm editorial, Botanical greens,
Ink & paper, and Citrus pop. The selected palette is saved by the Python server.

## Run it

In a terminal opened in this folder:

```bash
python3 server.py
```

Then visit [http://localhost:8000](http://localhost:8000). Stop the server with
`Ctrl+C`. Your profile, saved looks, collections, and messages are stored in
`mia_data.json` and stay there when the server stops.

## Where to look

- `server.py` is the Python side. `MiaHandler` serves the page, handles HTTP
  requests, checks user input, and updates the saved data.
- `home.html` is the page. Its JavaScript uses `fetch()` to ask Python for data
  and to send changes.
- `mia_data.json` is created the first time you save something. It is local app
  data, not source code.

## Python routes to explore

| Method | Route | What it does |
| --- | --- | --- |
| `GET` | `/api/state` | Send the saved profile, looks, collections, and messages as JSON |
| `POST` | `/api/profile` | Save the style profile |
| `POST` | `/api/theme` | Save the selected color theme |
| `POST` | `/api/saved/toggle` | Save or unsave a look |
| `POST` | `/api/boards` | Create a collection |
| `POST` | `/api/messages` | Add a message |

Try reading `do_GET`, then `do_POST`, then `update_data` in `server.py` to see
how a browser request becomes a Python function call. This is a learning
prototype; the built-in server is intended for local use, not public hosting.