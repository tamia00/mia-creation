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
    const photo = document.createElement("img");
    photo.src = image.url;
    photo.alt = image.alt;
    photo.loading = "lazy";
    figure.append(photo);

    const caption = document.createElement("figcaption");
    caption.textContent = image.title;
    figure.append(caption);
    gallery.append(figure);
  });
  message.append(gallery);
  chatMessages.append(message);
  chatMessages.scrollTop = chatMessages.scrollHeight;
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
