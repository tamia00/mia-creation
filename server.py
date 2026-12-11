"""Flask app for MyVibE, a simple fashion and room inspiration website."""

import json
import os
import uuid
from pathlib import Path
from urllib.parse import parse_qsl, quote, quote_plus, urlencode, urlsplit, urlunsplit

from flask import Flask, jsonify, redirect, render_template, request, send_from_directory, url_for
from werkzeug.utils import secure_filename


APP_FOLDER = Path(__file__).parent
DATA_FILE = APP_FOLDER / "mia_data.json"
UPLOAD_FOLDER = APP_FOLDER / "static" / "uploads"
ALLOWED_UPLOADS = {"png", "jpg", "jpeg", "gif", "webp"}
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

# Each inspiration is a small dictionary so it is easy to add more ideas.
INSPIRATIONS = [
    {
        "id": "everyday-denim",
        "title": "The everyday edit",
        "category": "Casual outfits",
        "kind": "outfit",
        "description": "Relaxed denim, a soft knit, and your favorite little details.",
        "image": "photo-1529139574466-a303027c1d8b",
        "alt": "Woman wearing a relaxed, layered street-style outfit",
        "color": "pink",
    },
    {
        "id": "soft-romance",
        "title": "Soft romance",
        "category": "Dressy outfits",
        "kind": "outfit",
        "description": "A floaty dress and delicate accessories for a special day.",
        "image": "photo-1490481651871-ab68de25d43d",
        "alt": "Carefully styled feminine outfit in soft neutral colors",
        "color": "lavender",
    },
    {
        "id": "weekend-cool",
        "title": "Weekend, but make it cute",
        "category": "Everyday style",
        "kind": "outfit",
        "description": "An easy outfit formula that feels comfy and put together.",
        "image": "photo-1483985988355-763728e1935b",
        "alt": "Friends browsing clothes together",
        "color": "cream",
    },
    {
        "id": "city-girl",
        "title": "A little city energy",
        "category": "Trendy outfits",
        "kind": "outfit",
        "description": "A confident layer-and-accessory moment made for going out.",
        "image": "photo-1539109136881-3be0616acf4b",
        "alt": "Fashion model in a polished city outfit",
        "color": "plum",
    },
    {
        "id": "colorful-layers",
        "title": "Colorful layers",
        "category": "Everyday style",
        "kind": "outfit",
        "description": "Mix your favorite colors with simple pieces you already own.",
        "image": "photo-1525507119028-ed4c629a60a3",
        "alt": "Colorful clothes arranged together",
        "color": "pink",
    },
    {
        "id": "closet-classics",
        "title": "Closet classics",
        "category": "Casual outfits",
        "kind": "outfit",
        "description": "A timeless little lineup for mornings when you need inspiration.",
        "image": "photo-1490481651871-ab68de25d43d",
        "alt": "Outfit pieces styled together",
        "color": "cream",
    },
    {
        "id": "off-duty-black",
        "title": "Off-duty in black",
        "category": "Casual outfits",
        "kind": "outfit",
        "description": "An oversized dark layer and crisp sneakers make an easy everyday uniform.",
        "image_url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQytEZDxKlEvMEgTMzWpJf5YPBH6Qvmz29MkJLCmw3FjA&s=10",
        "alt": "Casual dark hoodie and leggings with white sneakers and a cap",
        "color": "plum",
    },
    {
        "id": "comfy-zip-up",
        "title": "Comfy zip-up layers",
        "category": "Casual outfits",
        "kind": "outfit",
        "description": "A warm brown zip-up, simple tee, and relaxed black pants for a laid-back day.",
        "image_url": "https://i.pinimg.com/1200x/59/e8/c8/59e8c80f2844478d9336dc8bb82caa6f.jpg",
        "alt": "Brown zip-up hoodie layered over a white shirt with relaxed black pants",
        "color": "cream",
    },
    {
        "id": "patterned-knit",
        "title": "Pattern-play knit",
        "category": "Trendy outfits",
        "kind": "outfit",
        "description": "A star-pattern cardigan and loose-fit denim make a playful street-style look.",
        "image_url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQmzpMGLqBIvewSST2ro0trB4kA6MILBBE6O2agY5uCFQ&s=10",
        "alt": "Star-pattern knit cardigan styled with loose-fit neutral jeans",
        "color": "lavender",
    },
    {
        "id": "varsity-layer",
        "title": "Varsity in the mix",
        "category": "Trendy outfits",
        "kind": "outfit",
        "description": "A statement jacket, black denim, and classic sneakers keep this look sporty.",
        "image_url": "https://i.pinimg.com/236x/e5/74/09/e57409a3ba55470f94f258f7ac7e6529.jpg",
        "alt": "Black varsity jacket with black jeans and high-top sneakers",
        "color": "plum",
    },
    {
        "id": "pink-set",
        "title": "A pink moment",
        "category": "Dressy outfits",
        "kind": "outfit",
        "description": "A matching pink set brings a playful, polished feel to a cozy look.",
        "image_url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRtycpACO6c9ME-hOMiVgUFGOFC7gS232ImC9u8v7bANA&s=10",
        "alt": "Coordinated pink outfit with a matching beret",
        "color": "pink",
    },
    {
        "id": "sporty-off-duty",
        "title": "Sporty, off-duty",
        "category": "Everyday style",
        "kind": "outfit",
        "description": "A black activewear base with soft layers and a cap makes a simple athleisure look.",
        "image_url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcT8tauhNHVkmBJB4xwiQ077uBFQuxc_-onG5MqZRU_m1UHJfOzLYUdnzg1m&s=10",
        "alt": "Black activewear with a light sweatshirt layer and baseball cap",
        "color": "cream",
    },
    {
        "id": "pink-daydream",
        "title": "Pink daydream",
        "category": "Pink bedroom ideas",
        "kind": "decor",
        "description": "Blush bedding, soft light, and little details that feel like you.",
        "image": "photo-1616486338812-3dadae4b4ace",
        "alt": "Soft and inviting bedroom with warm pink details",
        "color": "pink",
    },
    {
        "id": "calm-corner",
        "title": "Your calm corner",
        "category": "Minimalist rooms",
        "kind": "decor",
        "description": "Clean lines and warm neutrals make room to breathe.",
        "image": "photo-1616486029423-aaa4789e8c9a",
        "alt": "Minimal, light-filled bedroom with neutral decor",
        "color": "cream",
    },
    {
        "id": "cozy-evening",
        "title": "Cozy evening in",
        "category": "Cozy bedroom ideas",
        "kind": "decor",
        "description": "Layered blankets, warm lamps, and a spot to curl up.",
        "image": "photo-1618221195710-dd6b41faaea6",
        "alt": "Cozy bedroom with layered fabrics and warm lighting",
        "color": "lavender",
    },
    {
        "id": "modern-retreat",
        "title": "Modern little retreat",
        "category": "Modern room designs",
        "kind": "decor",
        "description": "A fresh, simple room with a few pieces that make it personal.",
        "image": "photo-1600210492486-724fe5c67fb0",
        "alt": "Modern bedroom with a clean, airy design",
        "color": "plum",
    },
    {
        "id": "lavender-layers",
        "title": "Lavender layers",
        "category": "Pink bedroom ideas",
        "kind": "decor",
        "description": "Add a pretty color moment with pillows, art, or a cozy throw.",
        "image": "photo-1615874694520-474822394e73",
        "alt": "Bedroom with soft layered bedding and colorful accents",
        "color": "lavender",
    },
    {
        "id": "sunny-space",
        "title": "A sunny little space",
        "category": "Cozy bedroom ideas",
        "kind": "decor",
        "description": "Bring a bit of nature and sunshine into your favorite room.",
        "image": "photo-1616486029423-aaa4789e8c9a",
        "alt": "Bright room with natural details and soft decor",
        "color": "cream",
    },
    {
        "id": "stone-and-brass",
        "title": "Stone & brushed brass",
        "category": "Neutral bedrooms",
        "kind": "decor",
        "description": "A calm hotel-inspired bedroom with ivory bedding, a sculpted charcoal headboard, taupe layers, warm bedside lamps, and natural wood details.",
        "image_url": "https://images.unsplash.com/photo-1631049307264-da0ec9d70304?auto=format&fit=crop&w=900&q=80",
        "alt": "Neutral hotel bedroom with a charcoal headboard, white layered bedding, warm lamps, and a light wood nightstand",
        "color": "cream",
        "details": [
            "Ivory cotton bedding",
            "Charcoal panel headboard",
            "Brushed brass lamps",
            "Taupe knit throw",
            "Light wood nightstands",
            "Soft floor-length curtains",
        ],
    },
    {
        "id": "midnight-suite",
        "title": "Midnight hotel suite",
        "category": "Moody bedrooms",
        "kind": "decor",
        "description": "A dramatic charcoal feature wall meets a channel-tufted ivory bed, layered white linen, smoky gray pillows, sculptural brass lighting, and full-height curtains.",
        "image_url": "https://images.unsplash.com/photo-1616594039964-ae9021a400a0?auto=format&fit=crop&w=800&q=74",
        "alt": "Modern bedroom with a dark charcoal wall, ivory upholstered bed, white bedding, gray curtains, and brass lighting",
        "color": "plum",
        "details": [
            "Charcoal statement wall",
            "Channel-tufted ivory bed",
            "Layered white linen",
            "Smoky gray accent pillows",
            "Sculptural brass chandelier",
            "Matching bedside lamps",
            "Full-height gray curtains",
        ],
    },
    {
        "id": "neon-midnight",
        "title": "Neon midnight hideaway",
        "category": "Blue & violet bedrooms",
        "kind": "decor",
        "description": "Turn a dark bedroom into a cozy color story with deep bedding, a tufted bed, blue-violet LED glow, plush pillows, and soft layered textures.",
        "image_url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSwJt3Hdp-UEQ1l3FYtenYwj8Lp3k4SEGBeBolKcIRPuQ&s=10",
        "alt": "Dark bedroom with a tufted bed, dark bedding, and colorful LED lighting",
        "color": "lavender",
        "details": [
            "Deep charcoal bedding",
            "Tufted statement headboard",
            "Blue-violet LED accents",
            "Plush layered pillows",
            "Soft ambient lighting",
        ],
    },
    {
        "id": "botanical-night",
        "title": "Botanical night garden",
        "category": "Botanical green bedrooms",
        "kind": "decor",
        "description": "Build a cozy, layered retreat with dark bedding, leafy green plants, a vanity corner, warm twinkle lights, and soft accent textures.",
        "image_url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSFaDEdCs83vD9hcZo344ReMAgOpyEBgtduB76tt4RhVg&s=10",
        "alt": "Cozy bedroom with dark bedding, green plants, a vanity, and warm lights",
        "color": "cream",
        "details": [
            "Charcoal layered bedding",
            "Leafy green plants",
            "Vanity and mirror corner",
            "Warm string lights",
            "Soft textured cushions",
            "Cozy ambient glow",
        ],
    },
    {
        "id": "natural-lash-glow",
        "title": "Natural lash glow",
        "category": "Soft natural lashes",
        "kind": "beauty",
        "description": "A fresh portrait moodboard for soft brown liner, separated wispy lashes, peachy shimmer, and a hydrated rosy lip.",
        "image_url": "https://images.unsplash.com/photo-1524504388940-b1c1722653e1?auto=format&fit=crop&w=800&q=78",
        "alt": "Beauty portrait with soft, natural makeup and a clean neutral look",
        "color": "cream",
        "details": [
            "Separated natural-looking lashes",
            "Soft brown tightline",
            "Peach shimmer on the lids",
            "Fresh rosy lip gloss",
            "Light dewy complexion",
        ],
    },
    {
        "id": "wispy-cat-eye",
        "title": "Wispy cat-eye moment",
        "category": "Wispy lash looks",
        "kind": "beauty",
        "description": "A cool-toned editorial look to inspire lifted outer-corner lashes, a fine liner flick, and a touch of blue-violet light.",
        "image_url": "https://images.unsplash.com/photo-1534528741775-53994a69daeb?auto=format&fit=crop&w=800&q=78",
        "alt": "Close beauty portrait in cool blue-violet studio lighting",
        "color": "lavender",
        "details": [
            "Wispy outer-corner lash shape",
            "Fine lifted eyeliner flick",
            "Soft taupe shadow",
            "Blue-violet accent lighting",
            "Glossy neutral lip",
        ],
    },
    {
        "id": "soft-glam-lashes",
        "title": "Soft glam lashes",
        "category": "Soft glam lashes",
        "kind": "beauty",
        "description": "A polished beauty portrait for fluffy lashes, warm rose shadow, softly defined brows, and a rosy satin finish.",
        "image_url": "https://images.unsplash.com/photo-1488426862026-3ee34a7d66df?auto=format&fit=crop&w=800&q=78",
        "alt": "Portrait with polished soft-glam makeup and warm rosy tones",
        "color": "pink",
        "details": [
            "Fluffy, softly fanned lashes",
            "Warm rose and champagne shadow",
            "Softly defined brows",
            "Subtle cheek highlight",
            "Rosy satin lip",
        ],
    },
]

PINBOARD_INSPIRATIONS = [
    {
        "id": "dark-bedroom-pin",
        "title": "Lights down, cozy up",
        "category": "Dark Bedroom Inspiration",
        "kind": "decor",
        "description": "Bedroom with dark bedding and colorful LED lighting.",
        "image_url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSwJt3Hdp-UEQ1l3FYtenYwj8Lp3k4SEGBeBolKcIRPuQ&s=10",
        "alt": "Bedroom with a tufted bed, dark bedding, and colorful LED lighting",
    },
    {
        "id": "cozy-bedroom-pin",
        "title": "A soft, welcoming retreat",
        "category": "Cozy Bedroom Inspiration",
        "kind": "decor",
        "description": "Warm bedroom with dark bedding, vanity, plants, and soft lights.",
        "image_url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSFaDEdCs83vD9hcZo344ReMAgOpyEBgtduB76tt4RhVg&s=10",
        "alt": "Warm bedroom with dark bedding, a vanity, plants, and soft lights",
    },
    {
        "id": "luxury-interior-pin",
        "title": "Moody modern living",
        "category": "Luxury Dark Interior",
        "kind": "decor",
        "description": "Modern dark living room with black seating and warm accent lighting.",
        "image_url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSo_byM4UfIPuostwESS5mWLDda8kYuDU8g0PKjbHCbiw&s=10",
        "alt": "Modern dark living room with a black sofa and warm accent lighting",
    },
    {
        "id": "living-room-pin",
        "title": "Blush details, cozy feels",
        "category": "Living Room Inspiration",
        "kind": "decor",
        "description": "Living room with a dark sofa, blush cushions, and warm decor.",
        "image_url": "https://i.pinimg.com/736x/50/49/61/5049615887172002e93b8969f7c7cbae.jpg",
        "alt": "Living room with a dark sofa, blush cushions, and warm decor",
    },
]


def load_data():
    """Load saved favorites while keeping the existing project data intact."""
    if DATA_FILE.exists():
        try:
            with DATA_FILE.open(encoding="utf-8") as file:
                saved_data = json.load(file)
        except (json.JSONDecodeError, OSError):
            saved_data = {}
    else:
        saved_data = {}

    saved_data.setdefault("saved", [])
    saved_data.setdefault("boards", [])
    saved_data.setdefault("posts", [])
    saved_data.setdefault(
        "profile",
        {
            "name": "",
            "style": "A little bit of everything",
            "favorite_colors": "",
            "note": "",
        },
    )
    return saved_data


def save_data():
    """Store profile, favorites, boards, and posts in the JSON data file."""
    temp_file = DATA_FILE.with_suffix(".json.tmp")
    with temp_file.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)
    temp_file.replace(DATA_FILE)


data = load_data()


def render_gallery(title, description, kind=None, category=None, query=None):
    """Filter inspiration ideas and render a category or search page."""
    ideas = INSPIRATIONS
    if kind:
        ideas = [idea for idea in ideas if idea["kind"] == kind]
    if category:
        ideas = [idea for idea in ideas if idea["category"] == category]
    if query:
        search_words = query.casefold().split()
        ideas = [
            idea
            for idea in ideas
            if all(
                word in " ".join(
                    [idea["title"], idea["category"], idea["description"]]
                ).casefold()
                for word in search_words
            )
        ]

    return render_template(
        "gallery.html",
        title=title,
        description=description,
        ideas=ideas,
        saved_ids=data["saved"],
        category=category,
        query=query,
    )


@app.route("/")
def home():
    """Show featured ideas and a search box."""
    featured = [
        idea
        for idea in INSPIRATIONS
        if idea["id"] in {"everyday-denim", "pink-daydream", "cozy-evening"}
    ]
    outfit_board = [
        idea
        for idea in INSPIRATIONS
        if idea["kind"] == "outfit" and "image_url" in idea
    ]
    beauty_board = [
        idea for idea in INSPIRATIONS if idea["kind"] == "beauty"
    ]
    room_board = [
        idea
        for idea in INSPIRATIONS
        if idea["id"] in {"stone-and-brass", "midnight-suite"}
    ]
    return render_template(
        "home.html",
        featured=featured,
        outfit_board=outfit_board,
        room_board=room_board,
        beauty_board=beauty_board,
        saved_ids=data["saved"],
    )


@app.route("/outfits")
def outfits():
    """Show outfit inspiration and outfit category filters."""
    return render_gallery(
        "Outfit inspiration",
        "A little outfit inspo for whatever kind of day you’re having.",
        kind="outfit",
        category=request.args.get("category"),
    )


@app.route("/decor")
def decor():
    """Show bedroom and room inspiration."""
    return render_gallery(
        "Room decor",
        "Dream up a room that feels like your own happy place.",
        kind="decor",
        category=request.args.get("category"),
    )


@app.route("/beauty")
def beauty():
    """Show makeup and lash inspiration."""
    return render_gallery(
        "Lash & makeup inspiration",
        "Explore lash shapes and makeup moods, then save the looks you love.",
        kind="beauty",
        category=request.args.get("category"),
    )


@app.route("/search")
def search():
    """Search the titles, categories, and descriptions of all ideas."""
    query = request.args.get("q", "").strip()
    return render_gallery(
        f"Search: {query}" if query else "Find your inspiration",
        "Here are the ideas that match your search." if query else "Type a word to get started.",
        query=query or None,
    )


@app.route("/favorites")
def favorites():
    """Show the ideas the user has saved with the heart button."""
    saved_ideas = [
        idea for idea in INSPIRATIONS if idea["id"] in data["saved"]
    ]
    return render_template(
        "favorites.html",
        ideas=saved_ideas,
        saved_ids=data["saved"],
        boards=data["boards"],
    )


@app.route("/profile", methods=["GET", "POST"])
def profile():
    """Create and update a local MyVibE profile."""
    styles = [
        "A little bit of everything",
        "Casual and comfy",
        "Trendy and playful",
        "Soft and dressy",
        "Minimal and modern",
        "Cozy and colorful",
    ]
    error = None

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        style = request.form.get("style", "").strip()
        favorite_colors = request.form.get("favorite_colors", "").strip()
        note = request.form.get("note", "").strip()

        if len(name) > 40:
            error = "Please keep your name under 40 characters."
        elif len(favorite_colors) > 100:
            error = "Please keep your favorite colors under 100 characters."
        elif len(note) > 250:
            error = "Please keep your style note under 250 characters."
        elif style not in styles:
            error = "Please choose one of the available styles."
        else:
            data["profile"] = {
                "name": name,
                "style": style,
                "favorite_colors": favorite_colors,
                "note": note,
            }
            save_data()
            return redirect(url_for("profile", saved="1"))

    return render_template(
        "profile.html",
        profile=data["profile"],
        styles=styles,
        error=error,
        saved=request.args.get("saved") == "1",
    )


@app.post("/favorites/toggle")
def toggle_favorite():
    """Add or remove an idea from the favorites stored in mia_data.json."""
    idea_id = request.form.get("idea_id", "")
    known_ids = {idea["id"] for idea in INSPIRATIONS}
    if idea_id not in known_ids:
        return "That inspiration could not be found.", 404

    if idea_id in data["saved"]:
        data["saved"].remove(idea_id)
    else:
        data["saved"].append(idea_id)
    save_data()

    next_page = request.form.get("next", "")
    if not next_page.startswith("/") or next_page.startswith("//"):
        next_page = url_for("favorites")
    return redirect(next_page)


@app.route("/boards", methods=["GET", "POST"])
def boards():
    """Create boards and organize saved inspiration into collections."""
    error = None
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        if not name:
            error = "Give your board a name first."
        elif len(name) > 60:
            error = "Please keep board names under 60 characters."
        elif len(description) > 200:
            error = "Please keep board descriptions under 200 characters."
        else:
            data["boards"].append(
                {
                    "id": uuid.uuid4().hex,
                    "name": name,
                    "description": description,
                    "idea_ids": [],
                }
            )
            save_data()
            return redirect(url_for("boards"))

    board_ideas = {}
    for board in data["boards"]:
        board_ideas[board["id"]] = [
            idea for idea in INSPIRATIONS if idea["id"] in board["idea_ids"]
        ]
    favorite_ideas = [
        idea for idea in INSPIRATIONS if idea["id"] in data["saved"]
    ]
    return render_template(
        "boards.html",
        boards=data["boards"],
        board_ideas=board_ideas,
        favorite_ideas=favorite_ideas,
        saved_ids=data["saved"],
        error=error,
    )


@app.post("/boards/add")
def add_to_board():
    """Add a saved inspiration idea to one of the user's boards."""
    board_id = request.form.get("board_id", "")
    idea_id = request.form.get("idea_id", "")
    known_ids = {idea["id"] for idea in INSPIRATIONS}
    board = next(
        (item for item in data["boards"] if item["id"] == board_id),
        None,
    )
    if board is None or idea_id not in known_ids:
        return "That board or inspiration could not be found.", 404

    if idea_id not in board["idea_ids"]:
        board["idea_ids"].append(idea_id)
        save_data()
    return redirect(request.form.get("next", url_for("boards")))


@app.route("/community", methods=["GET", "POST"])
def community():
    """Share uploaded inspiration photos with everyone using this app."""
    error = None
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        category = request.form.get("category", "").strip()
        caption = request.form.get("caption", "").strip()
        upload = request.files.get("photo")

        if not title or len(title) > 60:
            error = "Add a title under 60 characters."
        elif category not in {"Outfit", "Room", "Other"}:
            error = "Choose an outfit, room, or other category."
        elif len(caption) > 250:
            error = "Please keep the caption under 250 characters."
        elif upload is None or not upload.filename:
            error = "Choose a photo to share."
        else:
            filename = secure_filename(upload.filename)
            extension = filename.rsplit(".", 1)[-1].casefold() if "." in filename else ""
            if extension not in ALLOWED_UPLOADS:
                error = "Upload a PNG, JPG, JPEG, GIF, or WebP image."
            else:
                stored_name = f"{uuid.uuid4().hex}.{extension}"
                upload.save(UPLOAD_FOLDER / stored_name)
                data["posts"].insert(
                    0,
                    {
                        "id": uuid.uuid4().hex,
                        "title": title,
                        "category": category,
                        "caption": caption,
                        "filename": stored_name,
                    },
                )
                save_data()
                return redirect(url_for("community", shared="1"))

    return render_template(
        "community.html",
        posts=data["posts"],
        error=error,
        shared=request.args.get("shared") == "1",
    )


@app.get("/uploads/<path:filename>")
def uploaded_file(filename):
    """Serve community-uploaded photos."""
    return send_from_directory(UPLOAD_FOLDER, filename)


@app.route("/ai")
def ai():
    """Show the simple Python-powered MyVibE AI chat."""
    return render_template("ai.html")


def get_ai_response(message):
    """Choose a friendly preset reply based on the user's message."""
    question = message.casefold()
    if any(word in question for word in ("wear", "outfit", "clothes", "style")):
        return (
            "Try starting with one piece you love, then keep the rest easy. "
            "A comfy top, your favorite jeans, and one fun accessory can make "
            "a cute outfit that still feels like you. ✨"
        )
    if any(word in question for word in ("bedroom", "room", "decor", "pink")):
        return (
            "For a dreamy bedroom, try blush or lavender accents with creamy "
            "bedding, warm lights, and a few favorite photos. You can make a "
            "big difference with pillows or a cozy throw! 🩷"
        )
    if any(word in question for word in ("color", "match", "together")):
        return (
            "Blush pink and cream feel soft and sweet; lavender and plum feel "
            "a little dreamy; and pink with denim blue is a fun everyday combo. "
            "Pick one main color and add one or two accents. 🎨"
        )
    if any(word in question for word in ("personal", "find", "my vibe", "my style")):
        return (
            "Save the outfits and rooms you keep coming back to. Look for "
            "little patterns—favorite colors, comfy shapes, or special details. "
            "Your style is whatever makes you feel most like yourself! 💖"
        )
    return (
        "Let’s find your vibe! Tell me if you want outfit ideas, a bedroom "
        "refresh, color combinations, or help discovering your personal style. ✨"
    )


CURATED_HOTSPOTS = {
    "everyday-denim": [
        {"name": "Relaxed blue denim jeans", "x": 55, "y": 68, "query": "women relaxed fit medium wash blue straight leg denim jeans"},
        {"name": "Soft cream knit sweater", "x": 48, "y": 38, "query": "women soft cream beige lightweight knit sweater"},
        {"name": "White casual sneakers", "x": 58, "y": 88, "query": "women white low top casual sneakers"},
    ],
    "soft-romance": [
        {"name": "Soft neutral floaty dress", "x": 52, "y": 52, "query": "women soft neutral cream floaty midi dress"},
        {"name": "Delicate gold accessories", "x": 72, "y": 28, "query": "women delicate gold jewelry accessories"},
    ],
    "weekend-cool": [
        {"name": "Casual neutral jacket", "x": 38, "y": 42, "query": "women casual neutral everyday jacket"},
        {"name": "Relaxed blue denim", "x": 58, "y": 62, "query": "women comfortable relaxed fit blue jeans"},
    ],
    "city-girl": [
        {"name": "Polished dark outfit", "x": 52, "y": 48, "query": "women polished black city outfit tailored jacket"},
        {"name": "Statement accessories", "x": 72, "y": 28, "query": "women statement gold accessories evening"},
    ],
    "colorful-layers": [
        {"name": "Colorful cardigan or top", "x": 50, "y": 38, "query": "women colorful layered cardigan bright colors"},
        {"name": "Everyday blue jeans", "x": 55, "y": 68, "query": "women casual blue denim jeans straight leg"},
    ],
    "closet-classics": [
        {"name": "Cream classic top", "x": 48, "y": 38, "query": "women cream neutral classic top"},
        {"name": "Blue classic jeans", "x": 55, "y": 68, "query": "women classic medium wash blue straight leg jeans"},
    ],
    "off-duty-black": [
        {"name": "Oversized black hoodie", "x": 50, "y": 38, "query": "women oversized black pullover hoodie"},
        {"name": "Black leggings", "x": 53, "y": 68, "query": "women high waist black leggings"},
        {"name": "White sneakers", "x": 58, "y": 88, "query": "women white chunky sneakers"},
        {"name": "Baseball cap", "x": 68, "y": 17, "query": "black women's baseball cap"},
    ],
    "comfy-zip-up": [
        {"name": "Brown zip-up hoodie", "x": 50, "y": 38, "query": "women warm brown zip up hoodie"},
        {"name": "White layering tee", "x": 50, "y": 54, "query": "women basic white crew neck t shirt"},
        {"name": "Relaxed black pants", "x": 53, "y": 70, "query": "women relaxed fit black pants"},
    ],
    "patterned-knit": [
        {"name": "Star-pattern knit cardigan", "x": 50, "y": 38, "query": "women star pattern knit cardigan neutral"},
        {"name": "Loose neutral jeans", "x": 55, "y": 68, "query": "women loose fit light wash neutral blue jeans"},
    ],
    "varsity-layer": [
        {"name": "Black varsity jacket", "x": 50, "y": 38, "query": "women black varsity bomber jacket"},
        {"name": "Black jeans", "x": 53, "y": 68, "query": "women black straight leg jeans"},
        {"name": "High-top sneakers", "x": 58, "y": 88, "query": "black white women's high top sneakers"},
    ],
    "pink-set": [
        {"name": "Matching pink outfit set", "x": 50, "y": 48, "query": "women matching pink two piece outfit set"},
        {"name": "Pink beret", "x": 50, "y": 18, "query": "women pink beret hat"},
    ],
    "sporty-off-duty": [
        {"name": "Black activewear set", "x": 50, "y": 54, "query": "women black activewear leggings sports bra set"},
        {"name": "Light sweatshirt layer", "x": 50, "y": 33, "query": "women light grey sweatshirt"},
        {"name": "Baseball cap", "x": 67, "y": 17, "query": "women neutral baseball cap"},
    ],
    "pink-daydream": [
        {"name": "Blush pink duvet cover", "x": 52, "y": 68, "query": "blush pink duvet cover bedding set"},
        {"name": "Blush upholstered headboard", "x": 52, "y": 36, "query": "blush pink upholstered bed headboard"},
        {"name": "Warm bedside lamp", "x": 20, "y": 45, "query": "warm white bedside table lamp bedroom"},
    ],
    "calm-corner": [
        {"name": "Cream neutral bedding", "x": 52, "y": 68, "query": "cream beige neutral linen duvet cover bedding"},
        {"name": "Light wood headboard", "x": 52, "y": 36, "query": "minimal light natural wood bed headboard"},
        {"name": "Minimal wood nightstand", "x": 20, "y": 55, "query": "minimal light oak wood nightstand"},
    ],
    "cozy-evening": [
        {"name": "Lavender cozy throw blanket", "x": 55, "y": 68, "query": "soft lavender cozy bed throw blanket"},
        {"name": "Neutral upholstered headboard", "x": 52, "y": 36, "query": "neutral fabric upholstered bed headboard"},
        {"name": "Warm bedside lamp", "x": 24, "y": 42, "query": "warm amber bedside table lamp"},
    ],
    "modern-retreat": [
        {"name": "Neutral modern bedding", "x": 52, "y": 68, "query": "modern cream neutral duvet cover bedding"},
        {"name": "Modern upholstered headboard", "x": 52, "y": 36, "query": "modern beige upholstered bed headboard"},
        {"name": "Minimal bedroom furniture", "x": 24, "y": 55, "query": "minimal modern natural wood bedside table"},
    ],
    "lavender-layers": [
        {"name": "Lavender bedding", "x": 52, "y": 68, "query": "lavender purple duvet cover bedding set"},
        {"name": "Soft neutral headboard", "x": 52, "y": 36, "query": "cream upholstered bed headboard"},
        {"name": "Colorful accent pillows", "x": 68, "y": 56, "query": "lavender pink decorative bed throw pillows"},
    ],
    "sunny-space": [
        {"name": "Cream sunny bedding", "x": 52, "y": 68, "query": "cream white cotton duvet cover bedding"},
        {"name": "Natural woven headboard", "x": 52, "y": 36, "query": "natural rattan woven bed headboard"},
        {"name": "Natural decor accents", "x": 76, "y": 48, "query": "natural wood bedroom decor accessories"},
    ],
    "stone-and-brass": [
        {"name": "Ivory layered bedding", "x": 52, "y": 68, "query": "ivory white cotton duvet cover layered bedding set"},
        {"name": "Charcoal panel headboard", "x": 54, "y": 38, "query": "charcoal gray upholstered panel bed headboard"},
        {"name": "Brushed brass bedside lamp", "x": 87, "y": 46, "query": "brushed brass bedroom bedside table lamp"},
        {"name": "Light wood nightstand", "x": 88, "y": 73, "query": "light oak bedroom nightstand drawer"},
        {"name": "Taupe textured throw", "x": 57, "y": 72, "query": "taupe beige chunky knit bed throw blanket"},
    ],
    "midnight-suite": [
        {"name": "Ivory channel-tufted bed", "x": 52, "y": 61, "query": "ivory channel tufted upholstered bed frame"},
        {"name": "Layered white bedding", "x": 55, "y": 73, "query": "layered white cotton duvet cover bedding set"},
        {"name": "Charcoal bedroom paint", "x": 24, "y": 44, "query": "dark charcoal gray bedroom wall paint"},
        {"name": "Sculptural brass chandelier", "x": 52, "y": 20, "query": "sculptural brushed brass bedroom chandelier"},
        {"name": "Gray floor-length curtains", "x": 91, "y": 43, "query": "full length warm gray bedroom curtains"},
        {"name": "Matching bedside lamp", "x": 88, "y": 55, "query": "warm brass bedroom bedside table lamp"},
        {"name": "Soft gray accent pillows", "x": 42, "y": 61, "query": "smoky gray textured decorative bed pillows"},
    ],
    "neon-midnight": [
        {"name": "Dark charcoal duvet set", "x": 52, "y": 67, "query": "charcoal black duvet cover bedding set"},
        {"name": "Tufted bed headboard", "x": 52, "y": 35, "query": "dark charcoal tufted upholstered bed headboard"},
        {"name": "Blue-violet LED strip lights", "x": 20, "y": 20, "query": "blue violet RGB LED strip lights bedroom"},
        {"name": "Plush accent pillows", "x": 64, "y": 56, "query": "purple blue plush throw pillows for bed"},
    ],
    "botanical-night": [
        {"name": "Charcoal layered comforter", "x": 52, "y": 67, "query": "charcoal black layered comforter duvet set"},
        {"name": "Leafy bedroom plant", "x": 18, "y": 43, "query": "leafy green indoor plant bedroom decor"},
        {"name": "Vanity and mirror", "x": 78, "y": 55, "query": "dark wood bedroom vanity table mirror"},
        {"name": "Warm string lights", "x": 42, "y": 18, "query": "warm white bedroom fairy string lights"},
        {"name": "Textured green cushions", "x": 63, "y": 58, "query": "sage green textured decorative bed pillows"},
    ],
    "natural-lash-glow": [
        {"name": "Natural wispy lash clusters", "x": 50, "y": 34, "query": "natural short wispy individual lash clusters"},
        {"name": "Soft brown eyeliner", "x": 50, "y": 34, "query": "soft brown pencil eyeliner for natural makeup"},
        {"name": "Peach shimmer eyeshadow", "x": 50, "y": 29, "query": "peach champagne shimmer eyeshadow single"},
        {"name": "Rosy lip gloss", "x": 50, "y": 60, "query": "sheer rosy pink lip gloss"},
    ],
    "wispy-cat-eye": [
        {"name": "Wispy cat-eye lashes", "x": 50, "y": 34, "query": "wispy cat eye false lash clusters outer corner"},
        {"name": "Fine-tip eyeliner", "x": 50, "y": 34, "query": "black fine tip liquid eyeliner pen"},
        {"name": "Taupe eyeshadow palette", "x": 50, "y": 29, "query": "cool taupe neutral eyeshadow palette"},
    ],
    "soft-glam-lashes": [
        {"name": "Fluffy soft-glam lashes", "x": 50, "y": 40, "query": "soft glam fluffy lightweight false eyelashes"},
        {"name": "Rose champagne eyeshadow", "x": 50, "y": 35, "query": "rose champagne shimmer eyeshadow palette"},
        {"name": "Brow defining pencil", "x": 50, "y": 30, "query": "natural brown eyebrow pencil"},
        {"name": "Rosy satin lipstick", "x": 50, "y": 68, "query": "rosy pink satin lipstick"},
    ],
    "dark-bedroom-pin": [
        {"name": "Dark upholstered headboard", "x": 52, "y": 34, "query": "charcoal dark tufted upholstered bed headboard"},
        {"name": "Dark bedding", "x": 52, "y": 67, "query": "charcoal black comforter duvet cover bedding set"},
        {"name": "Colorful bedroom LED lights", "x": 20, "y": 20, "query": "multicolor LED strip lights for bedroom"},
    ],
    "cozy-bedroom-pin": [
        {"name": "Dark bed comforter", "x": 52, "y": 67, "query": "dark charcoal black bed comforter duvet set"},
        {"name": "Bedroom vanity table", "x": 78, "y": 55, "query": "dark wood bedroom vanity table with mirror"},
        {"name": "Green indoor plant", "x": 18, "y": 43, "query": "small green indoor bedroom plant"},
        {"name": "Warm string lights", "x": 42, "y": 18, "query": "warm white bedroom string lights"},
    ],
    "luxury-interior-pin": [
        {"name": "Black living-room sofa", "x": 52, "y": 64, "query": "modern black upholstered living room sofa couch"},
        {"name": "Warm accent lighting", "x": 77, "y": 34, "query": "warm amber living room accent wall lighting"},
    ],
    "living-room-pin": [
        {
            "name": "Dark charcoal living-room sofa",
            "x": 68,
            "y": 59,
            "query": "dark charcoal black 3 seat living room sofa couch furniture",
            "exclude_terms": ["sofa cover", "couch cover", "slipcover"],
        },
        {"name": "Blush pink throw pillow", "x": 55, "y": 43, "query": "blush pink textured throw pillow for sofa"},
        {"name": "Dark wood coffee table", "x": 54, "y": 75, "query": "dark walnut rectangular living room coffee table"},
        {"name": "Blush floral wall art", "x": 43, "y": 19, "query": "blush pink floral framed wall art print"},
    ],
}


def build_shopping_links(query, kind, exclude_terms=()):
    """Build retailer searches and apply configured affiliate tracking."""
    search_query = query
    for term in exclude_terms:
        search_query += f' -"{term}"'
    encoded = quote_plus(search_query)
    amazon_url = f"https://www.amazon.com/s?k={encoded}"
    amazon_tag = os.environ.get("AMAZON_ASSOCIATE_TAG", "").strip()
    if amazon_tag:
        parts = urlsplit(amazon_url)
        query_params = parse_qsl(parts.query, keep_blank_values=True)
        query_params.append(("tag", amazon_tag))
        amazon_url = urlunsplit(
            (parts.scheme, parts.netloc, parts.path, urlencode(query_params), parts.fragment)
        )
    links = [{"name": "Amazon", "url": amazon_url, "affiliate": bool(amazon_tag)}]
    if kind == "outfit":
        name = "Fashion Nova"
        destination = f"https://www.fashionnova.com/search?q={encoded}"
        template = os.environ.get("FASHION_NOVA_AFFILIATE_URL_TEMPLATE", "").strip()
    elif kind == "beauty":
        name = "Ulta Beauty"
        destination = f"https://www.ulta.com/search?search={encoded}"
        template = os.environ.get("ULTA_AFFILIATE_URL_TEMPLATE", "").strip()
    else:
        name = "Wayfair"
        destination = f"https://www.wayfair.com/keyword.php?keyword={encoded}"
        template = os.environ.get("WAYFAIR_AFFILIATE_URL_TEMPLATE", "").strip()

    has_template_tokens = "{query}" in template or "{destination}" in template
    affiliate_url = template
    if "{query}" in affiliate_url:
        affiliate_url = affiliate_url.replace("{query}", encoded)
    if "{destination}" in affiliate_url:
        affiliate_url = affiliate_url.replace(
            "{destination}", quote(destination, safe="")
        )
    use_affiliate_url = (
        has_template_tokens and urlsplit(affiliate_url).scheme == "https"
    )
    links.append(
        {
            "name": name,
            "url": affiliate_url if use_affiliate_url else destination,
            "affiliate": use_affiliate_url,
        }
    )
    return links


def get_shopping_info(idea):
    """Return general and item-level shopping searches for an inspiration."""
    hotspot_data = CURATED_HOTSPOTS.get(idea["id"], [])

    return {
        "title": idea["title"],
        "image_url": (
            idea["image_url"]
            if "image_url" in idea
            else f"https://images.unsplash.com/{idea['image']}?auto=format&fit=crop&w=1100&q=85"
        ),
        "image_alt": idea["alt"],
        "kind": idea["kind"],
        "shopping_links": build_shopping_links(
            f"{idea['category']} {idea['title']}", idea["kind"]
        ),
        "hotspots": [
            {
                **hotspot,
                "shopping_links": build_shopping_links(
                    hotspot["query"],
                    idea["kind"],
                    hotspot.get("exclude_terms", ()),
                ),
            }
            for hotspot in hotspot_data
        ],
    }


@app.get("/api/inspiration/<idea_id>/shopping")
def inspiration_shopping(idea_id):
    """Return retailer searches and curated item hotspots for an inspiration."""
    idea = next(
        (
            item
            for item in (*INSPIRATIONS, *PINBOARD_INSPIRATIONS)
            if item["id"] == idea_id
        ),
        None,
    )
    if idea is None:
        return jsonify(error="That inspiration could not be found."), 404
    response = jsonify(get_shopping_info(idea))
    response.headers["Cache-Control"] = "no-store"
    return response


def get_chat_images(message, limit=4):
    """Find related curated or community photos for the chat request."""
    question = message.casefold()
    wants_photos = any(
        word in question
        for word in ("pic", "photo", "picture", "image", "show", "look", "look at")
    )
    if not wants_photos:
        return []

    matches = []
    asks_decor = any(word in question for word in ("bedroom", "room", "decor"))
    asks_outfit = any(word in question for word in ("outfit", "wear", "clothes", "style"))

    for idea in INSPIRATIONS:
        if asks_decor and idea["kind"] != "decor":
            continue
        if asks_outfit and idea["kind"] != "outfit":
            continue

        searchable = " ".join(
            [
                idea["title"],
                idea["category"],
                idea["description"],
                idea["alt"],
            ]
        ).casefold()
        search_words = [
            word
            for word in question.replace(",", " ").replace("/", " ").split()
            if len(word) > 3
            and word not in {
                "show",
                "picture",
                "pictures",
                "photo",
                "photos",
                "image",
                "images",
                "some",
                "with",
                "what",
            }
        ]
        if not search_words or any(word in searchable for word in search_words):
            if "image_url" in idea:
                image_url = idea["image_url"]
            else:
                image_url = (
                    f"https://images.unsplash.com/{idea['image']}"
                    "?auto=format&fit=crop&w=900&q=85"
                )
            matches.append(
                {
                    "title": idea["title"],
                    "alt": idea["alt"],
                    "url": image_url,
                    "kind": idea["kind"],
                    "shopping_query": idea["title"],
                    "shopping_links": build_shopping_links(
                        f"{idea['category']} {idea['title']}", idea["kind"]
                    ),
                    "hotspots": [
                        {
                            **hotspot,
                            "shopping_links": build_shopping_links(
                                hotspot["query"], idea["kind"]
                            ),
                        }
                        for hotspot in CURATED_HOTSPOTS.get(idea["id"], [])
                    ],
                }
            )
        if len(matches) >= limit:
            break

    if len(matches) < limit:
        category = "Room" if asks_decor else "Outfit" if asks_outfit else None
        for post in data["posts"]:
            if category and post["category"] != category:
                continue
            matches.append(
                {
                    "title": post["title"],
                    "alt": post["title"],
                    "url": url_for("uploaded_file", filename=post["filename"]),
                    "kind": "outfit" if post["category"] == "Outfit" else "decor",
                    "shopping_query": f"{post['category']} {post['title']}",
                    "shopping_links": build_shopping_links(
                        f"{post['category']} {post['title']}",
                        "outfit" if post["category"] == "Outfit" else "decor",
                    ),
                    "hotspots": [],
                }
            )
            if len(matches) >= limit:
                break

    return matches


@app.post("/api/chat")
def chat():
    """Reply to a chat message with a free, preset Python response."""
    request_data = request.get_json(silent=True) or {}
    if not isinstance(request_data, dict):
        return jsonify(error="Send your message as a JSON object."), 400
    message = request_data.get("message", "")
    if not isinstance(message, str) or not message.strip():
        return jsonify(error="Type a message first and I’ll help you brainstorm!"), 400
    if len(message) > 500:
        return jsonify(error="Please keep your message under 500 characters."), 400
    return jsonify(
        reply=get_ai_response(message),
        images=get_chat_images(message),
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
