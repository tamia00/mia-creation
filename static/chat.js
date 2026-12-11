// Send a message to Flask and add the Python assistant's reply to the chat.
const chatForm = document.querySelector("#chat-form");
const chatInput = document.querySelector("#chat-input");
const chatMessages = document.querySelector("#chat-messages");

function addMessage(text, sender) {
  const message = document.createElement("div");
  message.className = `chat-message ${sender}-message`;

  if (sender === "assistant") {
    const avatar = document.createElement("span");
    avatar.className = "message-avatar";
    avatar.setAttribute("aria-hidden", "true");
    avatar.textContent = "✿";
    message.append(avatar);
  }

  const paragraph = document.createElement("p");
  paragraph.textContent = text;
  message.append(paragraph);
  chatMessages.append(message);
  chatMessages.scrollTop = chatMessages.scrollHeight;
}

function addImageResults(images) {
  if (!images || images.length === 0) {
    return;
  }

  const message = document.createElement("div");
  message.className = "chat-message assistant-message";

  const avatar = document.createElement("span");
  avatar.className = "message-avatar";
  avatar.setAttribute("aria-hidden", "true");
  avatar.textContent = "✿";
  message.append(avatar);

  const gallery = document.createElement("div");
  gallery.className = "chat-image-gallery";
  images.forEach((image) => {
    const figure = document.createElement("figure");
    const photoWrap = document.createElement("div");
    photoWrap.className = "chat-photo-wrap";
    const photo = document.createElement("img");
    const hotspotButtons = [];
    photo.src = image.url;
    photo.alt = image.alt;
    photo.loading = "lazy";
    photo.tabIndex = 0;
    photo.setAttribute("role", "button");
    photo.setAttribute("aria-expanded", "false");
    photo.setAttribute("aria-label", `Show item hotspots on ${image.title}`);
    const toggleHotspots = () => {
      const visible = photoWrap.classList.toggle("hotspots-visible");
      photo.setAttribute("aria-expanded", String(visible));
      photo.setAttribute(
        "aria-label",
        `${visible ? "Hide" : "Show"} item hotspots on ${image.title}`,
      );
      hotspotButtons.forEach((hotspotButton) => {
        hotspotButton.setAttribute("aria-hidden", String(!visible));
        hotspotButton.tabIndex = visible ? 0 : -1;
      });
    };
    photo.addEventListener("click", toggleHotspots);
    photo.addEventListener("keydown", (event) => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        toggleHotspots();
      }
    });
    photoWrap.append(photo);

    (image.hotspots || []).forEach((hotspot) => {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "chat-hotspot";
      button.style.left = `${hotspot.x}%`;
      button.style.top = `${hotspot.y}%`;
      button.setAttribute("aria-label", `Shop similar ${hotspot.name}`);
      button.setAttribute("aria-hidden", "true");
      button.tabIndex = -1;
      button.title = `Shop similar: ${hotspot.name}`;
      button.textContent = "+";
      button.addEventListener("click", () => {
        showShoppingLinks(photoWrap, hotspot.name, hotspot.shopping_links);
      });
      hotspotButtons.push(button);
      photoWrap.append(button);
    });
    figure.append(photoWrap);

    const caption = document.createElement("figcaption");
    caption.textContent = image.title;
    figure.append(caption);

    const shopLinks = document.createElement("div");
    shopLinks.className = "chat-shop-links";
    const shopLabel = document.createElement("span");
    shopLabel.textContent = "Shop similar:";
    shopLinks.append(shopLabel);
    (image.shopping_links || []).forEach((link) => {
      const retailer = document.createElement("a");
      retailer.href = link.url;
      retailer.target = "_blank";
      retailer.rel = "noopener noreferrer";
      retailer.textContent = link.name;
      shopLinks.append(retailer);
    });
    const availability = document.createElement("small");
    availability.textContent = "Some links may be affiliate links. MyVibE may earn a commission on qualifying purchases at no extra cost. Check retailer prices and availability.";
    shopLinks.append(availability);
    figure.append(shopLinks);
    gallery.append(figure);
  });
  message.append(gallery);
  chatMessages.append(message);
  chatMessages.scrollTop = chatMessages.scrollHeight;
}

function showShoppingLinks(photoWrap, itemName, shoppingLinks) {
  photoWrap.querySelector(".chat-shopping-popover")?.remove();
  const popover = document.createElement("div");
  popover.className = "chat-shopping-popover";

  const title = document.createElement("strong");
  title.textContent = itemName;
  popover.append(title);
  (shoppingLinks || []).forEach((link) => {
    const retailer = document.createElement("a");
    retailer.href = link.url;
    retailer.target = "_blank";
    retailer.rel = "noopener noreferrer";
    retailer.textContent = `Find on ${link.name}`;
    popover.append(retailer);
  });
  const close = document.createElement("button");
  close.type = "button";
  close.className = "chat-popover-close";
  close.textContent = "Close";
  close.addEventListener("click", () => popover.remove());
  popover.append(close);
  photoWrap.append(popover);
}

async function sendMessage(text) {
  addMessage(text, "user");
  chatInput.value = "";
  chatInput.disabled = true;
  chatForm.querySelector("button").disabled = true;

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text }),
    });
    const result = await response.json();
    if (!response.ok) {
      throw new Error(result.error || "The assistant could not reply.");
    }
    addMessage(result.reply, "assistant");
    addImageResults(result.images);
  } catch (error) {
    addMessage(error.message || "Something went wrong. Please try again.", "assistant");
  } finally {
    chatInput.disabled = false;
    chatForm.querySelector("button").disabled = false;
    chatInput.focus();
  }
}

chatForm.addEventListener("submit", (event) => {
  event.preventDefault();
  const message = chatInput.value.trim();
  if (message) {
    sendMessage(message);
  }
});

document.querySelectorAll(".suggestion-chip").forEach((button) => {
  button.addEventListener("click", () => sendMessage(button.dataset.prompt));
});
