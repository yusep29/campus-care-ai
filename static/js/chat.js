
const chat = document.getElementById("chat");
const form = document.getElementById("chatForm");
const input = document.getElementById("message");
const sendBtn = document.getElementById("sendBtn");
const studentId = document.getElementById("studentId");

function addMessage(text, role) {
  const row = document.createElement("div");
  row.className = `message-row ${role}`;

  if (role === "assistant") {
    const avatar = document.createElement("div");
    avatar.className = "avatar-small";
    avatar.textContent = "✦";
    row.appendChild(avatar);
  }

  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = text;
  row.appendChild(bubble);
  chat.appendChild(row);
  chat.scrollTop = chat.scrollHeight;
}

function clearVisibleConversation() {
  chat.querySelectorAll(".message-row").forEach(row => row.remove());
}

async function resetConversationForStudentChange() {
  clearVisibleConversation();
  input.value = "";
  sendBtn.disabled = true;

  try {
    const response = await fetch("/api/reset", {
      method: "POST"
    });

    if (!response.ok) {
      throw new Error("Gagal mereset percakapan.");
    }

    addMessage(
      "Percakapan baru dimulai. Silakan sampaikan kebutuhan Anda.",
      "assistant"
    );
  } catch (err) {
    addMessage(
      "Tidak dapat memulai sesi baru. Silakan refresh halaman.",
      "assistant"
    );
  } finally {
    sendBtn.disabled = false;
    input.focus();
  }
}

async function sendMessage(text) {
  if (!text.trim() || sendBtn.disabled) return;

  const welcome = chat.querySelector(".welcome");
  if (welcome) welcome.remove();

  addMessage(text, "user");
  input.value = "";
  sendBtn.disabled = true;
  sendBtn.textContent = "Memproses...";

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({
        message: text,
        student_id: studentId.value
      })
    });

    const data = await response.json();

    addMessage(
      data.reply || data.error || "Tidak ada respons.",
      "assistant"
    );

    if (data.tool_log?.length) {
      const names = data.tool_log.map(x => x.tool).join(", ");
      addMessage(`Aktivitas agent: ${names}`, "assistant");
    }

  } catch (err) {
    addMessage(
      "Tidak dapat terhubung ke server. Pastikan Flask sedang berjalan.",
      "assistant"
    );
  } finally {
    sendBtn.disabled = false;
    sendBtn.textContent = "Kirim ↑";
    input.focus();
  }
}

form.addEventListener("submit", e => {
  e.preventDefault();
  sendMessage(input.value);
});

studentId.addEventListener("change", () => {
  resetConversationForStudentChange();
});

document.querySelectorAll("[data-prompt]").forEach(btn => {
  btn.addEventListener("click", () => {
    sendMessage(btn.dataset.prompt);
  });
});
