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
    const response = await fetch(`/api/inspiration/${encodeURIComponent(ideaId)}/shopping`);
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

    const preview = document.createElement("img");
    preview.className = "inspiration-preview";
    preview.src = result.image_url;
    preview.alt = result.image_alt;
    card.append(preview);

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
      const name = document.createElement("h4");
      name.textContent = hotspot.name;
      item.append(name);
      hotspot.shopping_links.forEach((link) => {
        const retailer = document.createElement("a");
        retailer.href = link.url;
        retailer.target = "_blank";
        retailer.rel = "noopener noreferrer";
        retailer.textContent = link.name;
        item.append(retailer);
      });
      items.append(item);
    });
    card.append(items);

    const note = document.createElement("p");
    note.className = "inspiration-stock-note";
    note.textContent = "Some links may be affiliate links; MyVibE may earn a commission on qualifying purchases at no extra cost to you. Retailers control current price, sizes, and availability.";
    card.append(note);

    inspirationModal.replaceChildren(card);
  } catch (error) {
    inspirationModal.innerHTML =
      `<div class="inspiration-modal-card"><p>${error.message}</p><button type="button" class="inspiration-modal-close" onclick="this.closest('.inspiration-modal-card').remove()">Close</button></div>`;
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
