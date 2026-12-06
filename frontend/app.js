// After deploying the Python API, paste its public URL here (without a trailing slash).
const API_BASE = "https://tisiy-text-to-speech.onrender.com/";

const textInput = document.getElementById("textInput");
const language = document.getElementById("language");
const generateBtn = document.getElementById("generateBtn");
const clearBtn = document.getElementById("clearBtn");
const charCount = document.getElementById("charCount");
const message = document.getElementById("message");
const resultPanel = document.getElementById("resultPanel");
const audioPlayer = document.getElementById("audioPlayer");
const downloadBtn = document.getElementById("downloadBtn");

textInput.addEventListener("input", () => {
  charCount.textContent = `${textInput.value.length.toLocaleString()} / 5,000`;
});

clearBtn.addEventListener("click", () => {
  textInput.value = "";
  textInput.dispatchEvent(new Event("input"));
  message.textContent = "Text cleared.";
  resultPanel.hidden = true;
  audioPlayer.pause();
  audioPlayer.removeAttribute("src");
});

generateBtn.addEventListener("click", async () => {
  const text = textInput.value.trim();
  if (!text) {
    message.textContent = "Enter some text first.";
    textInput.focus();
    return;
  }
  if (API_BASE.includes("YOUR-BACKEND-NAME")) {
    message.textContent = "Set API_BASE in app.js to your deployed backend URL first.";
    return;
  }

  generateBtn.disabled = true;
  generateBtn.querySelector("span").textContent = "Generating…";
  message.textContent = "Connecting to the speech service. This can take a moment.";
  resultPanel.hidden = true;

  try {
    const response = await fetch(`${API_BASE}/api/tts`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text, language: language.value })
    });

    if (!response.ok) {
      let detail = "Speech generation failed.";
      try {
        const data = await response.json();
        detail = data.detail || detail;
      } catch (_) {}
      throw new Error(detail);
    }

    const audioBlob = await response.blob();
    const audioUrl = URL.createObjectURL(audioBlob);
    audioPlayer.src = audioUrl;
    downloadBtn.href = audioUrl;
    resultPanel.hidden = false;
    message.textContent = "Speech generated successfully.";
    resultPanel.scrollIntoView({ behavior: "smooth", block: "nearest" });
  } catch (error) {
    message.textContent = error.message || "Could not reach the speech service. Please try again.";
  } finally {
    generateBtn.disabled = false;
    generateBtn.querySelector("span").textContent = "Generate speech";
  }
});
