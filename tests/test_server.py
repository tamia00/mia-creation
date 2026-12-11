"""Focused tests for the MyVibE pages, favorites, and chat assistant."""

import json
import os
import tempfile
import unittest
from io import BytesIO
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import server


class MyVibETestCase(unittest.TestCase):
    def setUp(self):
        self.original_data = server.data.copy()
        self.original_data_file = server.DATA_FILE
        self.original_upload_folder = server.UPLOAD_FOLDER
        self.temp_folder = tempfile.TemporaryDirectory()
        server.DATA_FILE = Path(self.temp_folder.name) / "mia_data.json"
        server.UPLOAD_FOLDER = Path(self.temp_folder.name) / "uploads"
        server.UPLOAD_FOLDER.mkdir()
        server.data.clear()
        server.data.update(
            {
                "saved": [],
                "profile": {
                    "name": "",
                    "style": "A little bit of everything",
                    "favorite_colors": "",
                    "note": "",
                },
                "boards": [],
                "posts": [],
            }
        )
        self.client = server.app.test_client()

    def tearDown(self):
        server.data.clear()
        server.data.update(self.original_data)
        server.DATA_FILE = self.original_data_file
        server.UPLOAD_FOLDER = self.original_upload_folder
        self.temp_folder.cleanup()

    def test_main_pages_and_search_load(self):
        for path in (
            "/",
            "/outfits",
            "/beauty",
            "/decor",
            "/favorites",
            "/profile",
            "/ai",
        ):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)

        response = self.client.get("/search?q=pink+bedroom")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Pink daydream", response.data)

        response = self.client.get("/decor?category=Blue%20%26%20violet%20bedrooms")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Neon midnight hideaway", response.data)

        response = self.client.get("/beauty?category=Wispy%20lash%20looks")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Wispy cat-eye moment", response.data)
        self.assertNotIn(b"Natural lash glow", response.data)

        outfits_page = self.client.get("/outfits")
        self.assertIn(b'data-inspiration-id="everyday-denim"', outfits_page.data)
        homepage = self.client.get("/")
        self.assertIn(b"Bedrooms with a little extra magic", homepage.data)
        self.assertIn(b"stone-and-brass", homepage.data)
        self.assertIn(b"Lash &amp; makeup inspiration", homepage.data)
        self.assertIn(b"natural-lash-glow", homepage.data)

    def test_lash_inspiration_has_relevant_shopping_hotspots(self):
        response = self.client.get(
            "/api/inspiration/wispy-cat-eye/shopping"
        )
        self.assertEqual(response.status_code, 200)
        retailers = {link["name"] for link in response.json["shopping_links"]}
        self.assertEqual(retailers, {"Amazon", "Ulta Beauty"})
        self.assertTrue(
            any("cat eye" in hotspot["query"] for hotspot in response.json["hotspots"])
        )

    def test_user_outfit_photos_show_on_home_and_outfit_gallery(self):
        user_photos = [
            idea
            for idea in server.INSPIRATIONS
            if idea["kind"] == "outfit" and "image_url" in idea
        ]
        self.assertEqual(len(user_photos), 6)

        homepage = self.client.get("/")
        outfits_page = self.client.get("/outfits")
        for idea in user_photos:
            image_url = idea["image_url"].replace("&", "&amp;").encode()
            with self.subTest(idea=idea["id"]):
                self.assertIn(image_url, homepage.data)
                self.assertIn(image_url, outfits_page.data)

        casual_page = self.client.get("/outfits?category=Casual%20outfits")
        self.assertIn(b"off-duty-black", casual_page.data)
        self.assertNotIn(b"pattern-play-knit", casual_page.data)

    def test_ai_page_shows_technology_photos_without_robots(self):
        response = self.client.get("/ai")
        self.assertIn(b"photo-1677442136019-21780ecad995", response.data)
        self.assertIn(b"photo-1518770660439-4636190af475", response.data)
        self.assertIn(b"photo-1535223289827-42f1e9919769", response.data)
        self.assertNotIn(b"photo-1485827404703-89b55fcc595e", response.data)

    def test_favorite_can_be_saved_and_removed(self):
        response = self.client.post(
            "/favorites/toggle",
            data={"idea_id": "everyday-denim", "next": "/favorites"},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(server.data["saved"], ["everyday-denim"])

        with server.DATA_FILE.open(encoding="utf-8") as file:
            self.assertEqual(json.load(file)["saved"], ["everyday-denim"])

        self.client.post(
            "/favorites/toggle",
            data={"idea_id": "everyday-denim", "next": "/favorites"},
        )
        self.assertEqual(server.data["saved"], [])

    def test_chat_responds_to_topics_and_rejects_empty_messages(self):
        response = self.client.post(
            "/api/chat", json={"message": "Give me pink bedroom ideas"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("bedroom", response.json["reply"])
        self.assertEqual(response.json["images"], [])

        response = self.client.post("/api/chat", json={"message": " "})
        self.assertEqual(response.status_code, 400)

        response = self.client.post("/api/chat", json=["not", "an", "object"])
        self.assertEqual(response.status_code, 400)

    def test_chat_picture_request_returns_related_images(self):
        response = self.client.post(
            "/api/chat",
            json={"message": "Show me pink outfit pictures"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertGreater(len(response.json["images"]), 0)
        for image in response.json["images"]:
            self.assertIn("title", image)
            self.assertIn("alt", image)
            self.assertIn("url", image)
            self.assertIn("shopping_links", image)
            retailers = {link["name"] for link in image["shopping_links"]}
            self.assertIn("Amazon", retailers)
            expected_retailer = (
                "Fashion Nova" if image["kind"] == "outfit" else "Wayfair"
            )
            self.assertIn(expected_retailer, retailers)
            for link in image["shopping_links"]:
                self.assertTrue(link["url"].startswith("https://"))
        hotspot_result = response.json["images"][0]
        if hotspot_result["title"] == "The everyday edit":
            self.assertGreater(len(hotspot_result["hotspots"]), 0)
            for hotspot in hotspot_result["hotspots"]:
                self.assertIn("name", hotspot)
                self.assertIn("x", hotspot)
                self.assertIn("y", hotspot)
                self.assertGreater(len(hotspot["shopping_links"]), 0)

        response = self.client.post(
            "/api/chat",
            json={"message": "Show me bedroom photos"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertGreater(len(response.json["images"]), 0)

    def test_inspiration_card_shopping_endpoint_returns_items(self):
        response = self.client.get("/api/inspiration/everyday-denim/shopping")
        self.assertEqual(response.status_code, 200)
        self.assertIn("no-store", response.headers["Cache-Control"])
        result = response.json
        self.assertEqual(result["title"], "The everyday edit")
        self.assertIn("image_url", result)
        self.assertTrue(result["image_url"].startswith("https://"))
        self.assertGreater(len(result["shopping_links"]), 0)
        self.assertGreater(len(result["hotspots"]), 0)
        retailers = {link["name"] for link in result["shopping_links"]}
        self.assertEqual(retailers, {"Amazon", "Fashion Nova"})
        for hotspot in result["hotspots"]:
            self.assertGreater(len(hotspot["shopping_links"]), 0)
            hotspot_retailers = {
                link["name"] for link in hotspot["shopping_links"]
            }
            self.assertEqual(hotspot_retailers, {"Amazon", "Fashion Nova"})
            fashion_nova = next(
                link
                for link in hotspot["shopping_links"]
                if link["name"] == "Fashion Nova"
            )
            self.assertIn("search?q=", fashion_nova["url"])

        for idea in (*server.INSPIRATIONS, *server.PINBOARD_INSPIRATIONS):
            with self.subTest(idea=idea["id"]):
                shopping_info = server.get_shopping_info(idea)
                self.assertGreater(len(shopping_info["hotspots"]), 0)
                for item in shopping_info["hotspots"]:
                    self.assertTrue(item["query"].strip())
                    self.assertGreaterEqual(item["x"], 0)
                    self.assertLessEqual(item["x"], 100)
                    self.assertGreaterEqual(item["y"], 0)
                    self.assertLessEqual(item["y"], 100)

        response = self.client.get("/api/inspiration/not-real/shopping")
        self.assertEqual(response.status_code, 404)

        room_response = self.client.get(
            "/api/inspiration/pink-daydream/shopping"
        )
        self.assertEqual(room_response.status_code, 200)
        room_retailers = {
            link["name"] for link in room_response.json["shopping_links"]
        }
        self.assertEqual(room_retailers, {"Amazon", "Wayfair"})
        room_items = {
            hotspot["name"]: hotspot["query"]
            for hotspot in room_response.json["hotspots"]
        }
        self.assertIn("Blush pink duvet cover", room_items)
        self.assertIn("blush pink", room_items["Blush pink duvet cover"])
        self.assertIn("Blush upholstered headboard", room_items)
        self.assertIn("blush pink", room_items["Blush upholstered headboard"])

    def test_living_room_hotspot_searches_for_sofa_not_slipcover(self):
        response = self.client.get(
            "/api/inspiration/living-room-pin/shopping"
        )
        self.assertEqual(response.status_code, 200)
        sofa = next(
            item
            for item in response.json["hotspots"]
            if "sofa" in item["name"].casefold()
        )
        query = sofa["query"].casefold()
        self.assertIn("living room sofa", query)
        self.assertIn("dark charcoal black", query)
        self.assertNotIn("cover", query)
        self.assertNotIn("bedroom", query)
        for link in sofa["shopping_links"]:
            parameters = parse_qs(urlsplit(link["url"]).query)
            search_terms = next(iter(parameters.values()))[0]
            self.assertIn('-"sofa cover"', search_terms)
            self.assertIn('-"couch cover"', search_terms)
            self.assertIn('-"slipcover"', search_terms)

        homepage = self.client.get("/")
        self.assertIn(b'data-inspiration-id="living-room-pin"', homepage.data)

    def test_affiliate_tracking_is_applied_only_when_configured(self):
        original_environment = {
            key: os.environ.get(key)
            for key in (
                "AMAZON_ASSOCIATE_TAG",
                "FASHION_NOVA_AFFILIATE_URL_TEMPLATE",
                "WAYFAIR_AFFILIATE_URL_TEMPLATE",
            )
        }
        try:
            for key in original_environment:
                os.environ.pop(key, None)

            ordinary_links = server.build_shopping_links(
                "relaxed denim jeans", "outfit"
            )
            self.assertTrue(all(not link["affiliate"] for link in ordinary_links))

            os.environ["AMAZON_ASSOCIATE_TAG"] = "sample-20"
            os.environ["FASHION_NOVA_AFFILIATE_URL_TEMPLATE"] = (
                "https://tracking.example/click?search={query}"
            )
            tracked_links = server.build_shopping_links(
                "relaxed denim jeans", "outfit"
            )
            amazon = next(link for link in tracked_links if link["name"] == "Amazon")
            fashion_nova = next(
                link for link in tracked_links if link["name"] == "Fashion Nova"
            )
            self.assertIn("tag=sample-20", amazon["url"])
            self.assertTrue(amazon["affiliate"])
            self.assertIn("search=relaxed+denim+jeans", fashion_nova["url"])
            self.assertTrue(fashion_nova["affiliate"])

            os.environ["FASHION_NOVA_AFFILIATE_URL_TEMPLATE"] = (
                "javascript:alert({query})"
            )
            safe_fallback = server.build_shopping_links(
                "relaxed denim jeans", "outfit"
            )
            fashion_nova = next(
                link for link in safe_fallback if link["name"] == "Fashion Nova"
            )
            self.assertTrue(
                fashion_nova["url"].startswith("https://www.fashionnova.com/")
            )
            self.assertFalse(fashion_nova["affiliate"])
        finally:
            for key, value in original_environment.items():
                if value is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = value

    def test_profile_can_be_saved_and_validated(self):
        response = self.client.post(
            "/profile",
            data={
                "name": "Mia",
                "style": "Casual and comfy",
                "favorite_colors": "pink and lavender",
                "note": "I love soft layers.",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(server.data["profile"]["name"], "Mia")
        self.assertEqual(server.data["profile"]["style"], "Casual and comfy")

        with server.DATA_FILE.open(encoding="utf-8") as file:
            saved = json.load(file)
        self.assertEqual(saved["profile"]["favorite_colors"], "pink and lavender")

        response = self.client.post(
            "/profile",
            data={
                "name": "Mia",
                "style": "Not a real style",
                "favorite_colors": "",
                "note": "",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Please choose one", response.data)

    def test_board_can_be_created_and_filled(self):
        response = self.client.post(
            "/boards",
            data={"name": "Pink room", "description": "Soft and cozy"},
        )
        self.assertEqual(response.status_code, 302)
        board = server.data["boards"][0]

        response = self.client.post(
            "/boards/add",
            data={
                "board_id": board["id"],
                "idea_id": "pink-daydream",
                "next": "/boards",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertIn("pink-daydream", board["idea_ids"])

    def test_community_upload_is_saved_and_served(self):
        response = self.client.post(
            "/community",
            data={
                "title": "My pink look",
                "category": "Outfit",
                "caption": "A cozy everyday outfit",
                "photo": (BytesIO(b"fake-image"), "look.png"),
            },
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 302)
        post = server.data["posts"][0]
        self.assertEqual(post["title"], "My pink look")

        response = self.client.get(
            f"/uploads/{post['filename']}"
        )
        self.assertEqual(response.status_code, 200)
        response.close()


if __name__ == "__main__":
    unittest.main()
