const toggle = document.getElementById("chat-toggle");
const panel = document.getElementById("chat");
const log = document.getElementById("log");
const form = document.getElementById("form");
const input = document.getElementById("msg");
let greeted = false;

// add a message bubble to the chat window
function add(text, who) {
  const el = document.createElement("div");
  el.className = "bubble " + who;
  el.textContent = text;
  log.appendChild(el);
  log.scrollTop = log.scrollHeight;
}

// open or close the chat window
function openChat(open) {
  panel.hidden = !open;
  toggle.hidden = open;
  if (open) {
    input.focus();
    if (!greeted) {
      add("Hi, I'm the CarePoint assistant. Ask about appointments, timings or fees.", "bot");
      greeted = true;
    }
  }
}

// send the user's message to the server and show the reply
async function send(text) {
  text = text.trim();
  if (!text) return;
  add(text, "user");

  const typing = document.createElement("div");
  typing.className = "typing";
  typing.textContent = "Typing...";
  log.appendChild(typing);
  log.scrollTop = log.scrollHeight;

  try {
    const res = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text }),
    });
    const data = await res.json();
    typing.remove();
    add(data.reply, "bot");
  } catch (e) {
    typing.remove();
    add("Connection problem. Please try again or call 1800-123-4567.", "bot");
  }
}

toggle.addEventListener("click", () => openChat(true));
document.getElementById("chat-close").addEventListener("click", () => openChat(false));

form.addEventListener("submit", (e) => {
  e.preventDefault();
  const value = input.value;
  input.value = "";
  send(value);
});