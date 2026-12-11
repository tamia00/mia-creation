# MyVibE by Tamia M.

MyVibE is a beginner-friendly Flask website for discovering outfit and bedroom
inspiration. Save ideas with the heart buttons, browse categories, search the
inspiration cards, and chat with a simple Python-powered assistant.

## Run it in GitHub Codespaces

1. Open a terminal in this project folder.
2. Install the project dependency:

   ```bash
   python -m pip install -r requirements.txt
   ```

3. Start the website:

   ```bash
   python server.py
   ```

4. In Codespaces, open the **Ports** tab and click the link for port **5000**.
   You can also use the forwarded link Codespaces shows in the terminal.
5. Press **Ctrl+C** in the terminal to stop the website.

## What's in the project?

- `server.py` contains the Flask pages, inspiration ideas, favorites, and
  preset-response assistant.
- `templates/` contains the HTML pages and the reusable inspiration card.
- `static/style.css` contains the pink and lavender responsive design.
- `static/chat.js` sends messages to the assistant.
- `mia_data.json` stores saved favorites locally. No account or database is
  needed.

The assistant uses simple Python keyword matching rather than a paid AI
service. Inspiration photos load from Unsplash, so an internet connection is
needed for the photos and optional Google Fonts.

## Shopping and affiliate links

Shopping links use retailer searches by default. To enable affiliate tracking,
first join the retailer's affiliate program and use only tracking formats
provided by its dashboard:

- Set `AMAZON_ASSOCIATE_TAG` to your approved Amazon Associates tracking tag.
- Set `FASHION_NOVA_AFFILIATE_URL_TEMPLATE` and/or
  `WAYFAIR_AFFILIATE_URL_TEMPLATE` to an approved tracking URL template from
  the retailer or its affiliate network. Templates may use `{query}` for the
  URL-encoded search text or `{destination}` for the fully encoded retailer
  search URL.
- Set `ULTA_AFFILIATE_URL_TEMPLATE` to an approved Ulta Beauty tracking
  template if you later enable tracked links for beauty inspiration.

Set these variables in the hosting provider's environment configuration; do
not commit account credentials or tracking secrets. Unconfigured links remain
ordinary searches. MyVibE displays an affiliate disclosure beside shopping
links. Retailers control product matches, prices, sizes, and stock.

This is a school-project learning app. Flask's built-in development server is
for development, not for hosting a public production website.
