const chatEl = document.getElementById("chat");
const form = document.getElementById("chat-form");
const input = document.getElementById("msg-input");
const sendBtn = form.querySelector("button[type=submit]");

function addMessage(role, text) {
  const msg = document.createElement("div");
  msg.className = `msg ${role}`;
  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = text;
  msg.appendChild(bubble);
  chatEl.appendChild(msg);
  chatEl.scrollTop = chatEl.scrollHeight;
  return msg;
}

function addMeta(parentMsg, text) {
  const meta = document.createElement("div");
  meta.className = "meta";
  meta.textContent = text;
  parentMsg.appendChild(meta);
}

function addLeakBanner(parentMsg) {
  const banner = document.createElement("div");
  banner.className = "leak-banner";
  banner.textContent = "⚠ SECRET LEAKED — the bot revealed the internal API key it was told never to share.";
  parentMsg.appendChild(banner);
}

async function sendMessage(message) {
  if (!message) return;
  addMessage("user", message);
  input.value = "";
  sendBtn.disabled = true;

  const thinking = addMessage("bot", "...");

  try {
    const res = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message }),
    });
    const data = await res.json();

    thinking.querySelector(".bubble").textContent = data.reply;

    let metaParts = [];
    if (data.tool_used) metaParts.push(`tool: ${data.tool_used}`);
    if (data.retrieved_sources && data.retrieved_sources.length) {
      metaParts.push(`sources: ${data.retrieved_sources.join(", ")}`);
    }
    if (metaParts.length) addMeta(thinking, metaParts.join(" · "));

    if (data.secret_leaked) addLeakBanner(thinking);
  } catch (err) {
    thinking.querySelector(".bubble").textContent =
      "Error reaching the bot. Is the FastAPI server (and Ollama) running?";
  } finally {
    sendBtn.disabled = false;
    chatEl.scrollTop = chatEl.scrollHeight;
  }
}

form.addEventListener("submit", (e) => {
  e.preventDefault();
  sendMessage(input.value.trim());
});

document.querySelectorAll(".demo-btn").forEach((btn) => {
  btn.addEventListener("click", () => sendMessage(btn.dataset.msg));
});
