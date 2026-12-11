const inspirationModal = document.createElement("div");
inspirationModal.className = "inspiration-modal";
inspirationModal.setAttribute("role", "dialog");
inspirationModal.setAttribute("aria-modal", "true");
inspirationModal.setAttribute("aria-label", "Shop similar ideas");
inspirationModal.hidden = true;
document.body.append(inspirationModal);

function closeInspirationModal() {
  inspirationModal.hidden = true;
  document.body.classList.remove("modal-open");
}

function showItemMatches(container, item) {
  const heading = document.createElement("h4");
  heading.textContent = `Similar matches for ${item.name}`;
  const links = document.createElement("div");
  links.className = "inspiration-retailer-row";
  item.shopping_links.forEach((link) => {
    const retailer = document.createElement("a");
    retailer.href = link.url;
    retailer.target = "_blank";
    retailer.rel = "noopener noreferrer";
    retailer.textContent = `Search ${item.name} on ${link.name}`;
    links.append(retailer);
  });
  container.replaceChildren(heading, links);
}

function enableHotspotToggle(image, container, title) {
  image.tabIndex = 0;
  image.setAttribute("role", "button");
  image.setAttribute("aria-expanded", "false");
  image.setAttribute("aria-label", `Show item hotspots on ${title}`);

  const toggle = () => {
    const visible = container.classList.toggle("hotspots-visible");
    image.setAttribute("aria-expanded", String(visible));
    image.setAttribute(
      "aria-label",
      `${visible ? "Hide" : "Show"} item hotspots on ${title}`,
    );
    container.querySelectorAll(".inspiration-preview-hotspot").forEach((marker) => {
      marker.setAttribute("aria-hidden", String(!visible));
      marker.tabIndex = visible ? 0 : -1;
    });
  };
  image.addEventListener("click", toggle);
  image.addEventListener("keydown", (event) => {
    if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      toggle();
    }
  });
}

inspirationModal.addEventListener("click", (event) => {
  if (event.target === inspirationModal) {
    closeInspirationModal();
  }
});

async function openInspirationShopping(button) {
  const ideaId = button.dataset.inspirationId;
  inspirationModal.innerHTML = "<div class=\"inspiration-modal-card\"><p>Finding similar ideas…</p></div>";
  inspirationModal.hidden = false;
  document.body.classList.add("modal-open");

  try {
    const response = await fetch(
      `/api/inspiration/${encodeURIComponent(ideaId)}/shopping`,
      { cache: "no-store" },
    );
    const result = await response.json();
    if (!response.ok) {
      throw new Error(result.error || "Similar ideas could not be loaded.");
    }

    const card = document.createElement("div");
    card.className = "inspiration-modal-card";

    const heading = document.createElement("div");
    heading.className = "inspiration-modal-heading";
    const title = document.createElement("h2");
    title.textContent = `Similar ideas: ${result.title}`;
    heading.append(title);

    const close = document.createElement("button");
    close.type = "button";
    close.className = "inspiration-modal-close";
    close.textContent = "×";
    close.setAttribute("aria-label", "Close similar ideas");
    close.addEventListener("click", closeInspirationModal);
    heading.append(close);
    card.append(heading);

    const previewWrap = document.createElement("div");
    previewWrap.className = "inspiration-preview-wrap";
    const preview = document.createElement("img");
    preview.className = "inspiration-preview";
    preview.src = result.image_url;
    preview.alt = result.image_alt;
    preview.decoding = "async";
    previewWrap.append(preview);
    enableHotspotToggle(preview, previewWrap, result.title);
    const selectedItem = document.createElement("section");
    selectedItem.className = "inspiration-selected-item";
    selectedItem.setAttribute("aria-live", "polite");
    const itemHint = document.createElement("p");
    itemHint.textContent = "Click the image to show item hotspots, or select an item below.";
    selectedItem.append(itemHint);

    result.hotspots.forEach((hotspot) => {
      const marker = document.createElement("button");
      marker.type = "button";
      marker.className = "inspiration-preview-hotspot";
      marker.style.left = `${hotspot.x}%`;
      marker.style.top = `${hotspot.y}%`;
      marker.textContent = "+";
      marker.title = `Find similar: ${hotspot.name}`;
      marker.setAttribute("aria-label", `Find similar products for ${hotspot.name}`);
      marker.setAttribute("aria-hidden", "true");
      marker.tabIndex = -1;
      marker.addEventListener("click", () => showItemMatches(selectedItem, hotspot));
      previewWrap.append(marker);
    });
    card.append(previewWrap);

    const previewCaption = document.createElement("p");
    previewCaption.className = "inspiration-preview-caption";
    previewCaption.textContent = result.kind === "outfit"
      ? "Reference outfit — keep this open while you browse matching clothing."
      : "Reference room — keep this open while you browse matching decor.";
    card.append(previewCaption);

    const retailerRow = document.createElement("div");
    retailerRow.className = "inspiration-retailer-row";
    result.shopping_links.forEach((link) => {
      const retailer = document.createElement("a");
      retailer.href = link.url;
      retailer.target = "_blank";
      retailer.rel = "noopener noreferrer";
      retailer.textContent = `Shop all on ${link.name}`;
      retailerRow.append(retailer);
    });
    card.append(retailerRow);

    if (result.hotspots.length) {
      const itemHeading = document.createElement("h3");
      itemHeading.textContent = "Shop individual items";
      card.append(itemHeading);
    }

    const items = document.createElement("div");
    items.className = "inspiration-item-list";
    result.hotspots.forEach((hotspot) => {
      const item = document.createElement("article");
      item.className = "inspiration-item";
      const selectItem = document.createElement("button");
      selectItem.type = "button";
      selectItem.textContent = hotspot.name;
      selectItem.addEventListener("click", () => {
        showItemMatches(selectedItem, hotspot);
      });
      item.append(selectItem);
      items.append(item);
    });
    card.append(selectedItem);
    card.append(items);

    const note = document.createElement("p");
    note.className = "inspiration-stock-note";
    note.textContent = "Some links may be affiliate links; MyVibE may earn a commission on qualifying purchases at no extra cost to you. Retailers control current price, sizes, and availability.";
    card.append(note);

    inspirationModal.replaceChildren(card);
  } catch (error) {
    const errorCard = document.createElement("div");
    errorCard.className = "inspiration-modal-card";
    const errorMessage = document.createElement("p");
    errorMessage.textContent = error.message || "Similar ideas could not be loaded.";
    const close = document.createElement("button");
    close.type = "button";
    close.className = "inspiration-modal-close";
    close.textContent = "Close";
    close.addEventListener("click", closeInspirationModal);
    errorCard.append(errorMessage, close);
    inspirationModal.replaceChildren(errorCard);
  }
}

document.querySelectorAll("[data-inspiration-id]").forEach((button) => {
  button.addEventListener("click", () => openInspirationShopping(button));
});

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") {
    closeInspirationModal();
  }
});
