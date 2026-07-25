document.addEventListener("DOMContentLoaded", () => {
  // DOM Elements
  const openSettingsBtn = document.getElementById("openSettingsBtn");
  const closeSettingsBtn = document.getElementById("closeSettingsBtn");
  const settingsDrawer = document.getElementById("settingsDrawer");
  const drawerOverlay = document.getElementById("drawerOverlay");

  const apiKeyInput = document.getElementById("apiKeyInput");
  const geminiModelSelect = document.getElementById("geminiModelSelect");
  const whisperModelSelect = document.getElementById("whisperModelSelect");
  const targetLanguageSelect = document.getElementById("targetLanguageSelect");
  const summaryStyleSelect = document.getElementById("summaryStyleSelect");
  const saveSettingsBtn = document.getElementById("saveSettingsBtn");

  const apiKeyStatus = document.getElementById("apiKeyStatus");
  const ffmpegStatus = document.getElementById("ffmpegStatus");

  const videoUrlInput = document.getElementById("videoUrlInput");
  const generateBtn = document.getElementById("generateBtn");

  const videoPreviewCard = document.getElementById("videoPreviewCard");
  const previewImg = document.getElementById("previewImg");
  const previewTitle = document.getElementById("previewTitle");
  const previewAuthor = document.getElementById("previewAuthor");
  const previewDuration = document.getElementById("previewDuration");

  const progressCard = document.getElementById("progressCard");
  const step1 = document.getElementById("step1");
  const step2 = document.getElementById("step2");
  const step3 = document.getElementById("step3");

  const errorAlert = document.getElementById("errorAlert");
  const errorMessage = document.getElementById("errorMessage");

  const resultsContainer = document.getElementById("resultsContainer");
  const summaryMarkdown = document.getElementById("summaryMarkdown");
  const transcriptTextarea = document.getElementById("transcriptTextarea");

  const infoTitle = document.getElementById("infoTitle");
  const infoAuthor = document.getElementById("infoAuthor");
  const infoDuration = document.getElementById("infoDuration");
  const infoLang = document.getElementById("infoLang");

  const downloadMdBtn = document.getElementById("downloadMdBtn");
  const downloadTxtBtn = document.getElementById("downloadTxtBtn");
  const copySummaryBtn = document.getElementById("copySummaryBtn");
  const toast = document.getElementById("toast");

  let currentSummaryText = "";
  let currentTranscriptText = "";
  let currentVideoInfo = null;

  // Initialize System Configuration
  async function initConfig() {
    try {
      const res = await fetch("/api/config");
      const data = await res.json();

      // Update Status Pills
      if (data.api_key_configured) {
        apiKeyStatus.innerHTML = '<span class="status-dot ok"></span><span class="status-label">API Key Ready</span>';
      } else {
        apiKeyStatus.innerHTML = '<span class="status-dot warning"></span><span class="status-label">API Key Missing</span>';
      }

      if (data.ffmpeg_ready) {
        ffmpegStatus.innerHTML = '<span class="status-dot ok"></span><span class="status-label">FFmpeg Ready</span>';
      } else {
        ffmpegStatus.innerHTML = '<span class="status-dot error"></span><span class="status-label">FFmpeg Missing</span>';
      }

      // Populate Gemini Models
      geminiModelSelect.innerHTML = "";
      data.available_gemini_models.forEach(m => {
        const opt = document.createElement("option");
        opt.value = m;
        opt.textContent = m;
        if (m === data.default_gemini_model) opt.selected = true;
        geminiModelSelect.appendChild(opt);
      });

      // Populate Whisper Models
      whisperModelSelect.innerHTML = "";
      data.available_whisper_models.forEach(m => {
        const opt = document.createElement("option");
        opt.value = m;
        opt.textContent = m;
        if (m === data.default_whisper_model) opt.selected = true;
        whisperModelSelect.appendChild(opt);
      });

      if (data.api_key) {
        apiKeyInput.value = data.api_key;
      }
    } catch (e) {
      console.error("Config fetch error:", e);
    }
  }

  // Drawer Toggle Handlers
  function openDrawer() {
    settingsDrawer.classList.add("active");
    drawerOverlay.classList.add("active");
  }

  function closeDrawer() {
    settingsDrawer.classList.remove("active");
    drawerOverlay.classList.remove("active");
  }

  openSettingsBtn.addEventListener("click", openDrawer);
  closeSettingsBtn.addEventListener("click", closeDrawer);
  drawerOverlay.addEventListener("click", closeDrawer);
  saveSettingsBtn.addEventListener("click", () => {
    closeDrawer();
    showToast("Settings applied!");
  });

  // Debounced Video Info Preview Fetch
  let debounceTimer;
  videoUrlInput.addEventListener("input", () => {
    clearTimeout(debounceTimer);
    const url = videoUrlInput.value.trim();
    if (!url || !url.includes("youtube")) {
      videoPreviewCard.classList.add("hidden");
      return;
    }

    debounceTimer = setTimeout(async () => {
      try {
        const res = await fetch("/api/video-info", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ url })
        });
        if (!res.ok) return;

        const info = await res.json();
        currentVideoInfo = info;

        previewImg.src = info.thumbnail || "";
        previewTitle.textContent = info.title || "YouTube Video";
        previewAuthor.textContent = `👤 ${info.author || "Channel"}`;
        previewDuration.textContent = `⏱️ ${info.formatted_duration || "00:00"}`;

        videoPreviewCard.classList.remove("hidden");
      } catch (e) {
        console.error("Video preview error:", e);
      }
    }, 500);
  });

  // Summarize Workflow
  generateBtn.addEventListener("click", async () => {
    const url = videoUrlInput.value.trim();
    if (!url) {
      showError("Please enter a valid YouTube video URL.");
      return;
    }

    hideError();
    resultsContainer.classList.add("hidden");
    progressCard.classList.remove("hidden");
    resetStepper();

    generateBtn.disabled = true;

    try {
      // Step 1 Active
      setStepActive(step1);
      await delay(400);

      // Step 2 Active
      setStepCompleted(step1);
      setStepActive(step2);

      const requestBody = {
        url,
        gemini_model: geminiModelSelect.value,
        whisper_model: whisperModelSelect.value,
        target_language: targetLanguageSelect.value,
        summary_style: summaryStyleSelect.value,
        api_key: apiKeyInput.value.trim() || null
      };

      // Execute API Call
      setStepActive(step3);
      const response = await fetch("/api/summarize", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(requestBody)
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Failed to generate summary.");
      }

      setStepCompleted(step2);
      setStepCompleted(step3);

      // Store Data
      currentSummaryText = data.summary;
      currentTranscriptText = data.transcript;

      // Render Markdown
      summaryMarkdown.innerHTML = marked.parse(data.summary);
      transcriptTextarea.value = data.transcript;

      // Render Info Details
      if (currentVideoInfo) {
        infoTitle.textContent = currentVideoInfo.title;
        infoAuthor.textContent = currentVideoInfo.author;
        infoDuration.textContent = currentVideoInfo.formatted_duration;
      }
      infoLang.textContent = data.detected_language;

      // Show Results
      progressCard.classList.add("hidden");
      resultsContainer.classList.remove("hidden");
      resultsContainer.scrollIntoView({ behavior: "smooth" });

    } catch (e) {
      progressCard.classList.add("hidden");
      showError(e.message || "An unexpected error occurred during processing.");
    } finally {
      generateBtn.disabled = false;
    }
  });

  // Tab Switching
  const tabBtns = document.querySelectorAll(".tab-btn");
  const tabContents = document.querySelectorAll(".tab-content");

  tabBtns.forEach(btn => {
    btn.addEventListener("click", () => {
      tabBtns.forEach(b => b.classList.remove("active"));
      tabContents.forEach(c => c.classList.remove("active"));

      btn.classList.add("active");
      const tabId = btn.getAttribute("data-tab");
      document.getElementById(tabId).classList.add("active");
    });
  });

  // Action Buttons
  downloadMdBtn.addEventListener("click", () => {
    downloadFile("video_summary.md", currentSummaryText, "text/markdown");
  });

  downloadTxtBtn.addEventListener("click", () => {
    downloadFile("transcript.txt", currentTranscriptText, "text/plain");
  });

  copySummaryBtn.addEventListener("click", () => {
    navigator.clipboard.writeText(currentSummaryText);
    showToast("Summary copied to clipboard!");
  });

  // Helpers
  function setStepActive(el) {
    el.classList.add("active");
  }

  function setStepCompleted(el) {
    el.classList.remove("active");
    el.classList.add("completed");
  }

  function resetStepper() {
    [step1, step2, step3].forEach(s => {
      s.classList.remove("active", "completed");
    });
  }

  function showError(msg) {
    errorMessage.textContent = msg;
    errorAlert.classList.remove("hidden");
  }

  function hideError() {
    errorAlert.classList.add("hidden");
  }

  function showToast(msg) {
    toast.textContent = msg;
    toast.classList.add("show");
    setTimeout(() => toast.classList.remove("show"), 2500);
  }

  function downloadFile(filename, text, mime) {
    const blob = new Blob([text], { type: mime });
    const link = document.createElement("a");
    link.href = URL.createObjectURL(blob);
    link.download = filename;
    link.click();
    URL.revokeObjectURL(link.href);
  }

  function delay(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
  }

  // Run initial config fetch
  initConfig();
});
