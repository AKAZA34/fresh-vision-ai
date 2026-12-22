/**
 * FreshVision AI — Frontend Interactions
 * - Mobile nav, alerts, confirm dialogs
 * - Drag-and-drop image upload + loading overlay
 * - Live Camera Detection (getUserMedia, Capture, Retake, Switch Camera, Stop Camera)
 *   using the exact same backend validation & AI pipeline (/api/analyze).
 */

document.addEventListener("DOMContentLoaded", () => {
  // Helper: safely escape HTML for dynamically rendered camera results.
  const escapeHtml = (value) =>
    String(value ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");

  // Loading overlay helper
  const scanOverlay = document.getElementById("scanOverlay");
  const scanOverlayText = document.getElementById("scanOverlayText");
  const setScanning = (active, text) => {
    if (!scanOverlay) return;
    if (text && scanOverlayText) scanOverlayText.textContent = text;
    scanOverlay.classList.toggle("active", Boolean(active));
  };

  // 1. Mobile navigation drawer toggle
  const navToggle = document.getElementById("navToggle");
  const navLinks = document.getElementById("navLinks");
  if (navToggle && navLinks) {
    navToggle.addEventListener("click", () => {
      const isOpen = navLinks.classList.toggle("open");
      navToggle.setAttribute("aria-expanded", String(isOpen));
    });
  }

  // 2. Dismissible flash alerts
  document.querySelectorAll("[data-dismiss-alert]").forEach((button) => {
    button.addEventListener("click", () => {
      const alertBox = button.closest(".alert");
      if (alertBox) alertBox.remove();
    });
  });

  // 3. Confirmation dialogs for destructive actions
  document.querySelectorAll("form[data-confirm]").forEach((form) => {
    form.addEventListener("submit", (event) => {
      const message = form.getAttribute("data-confirm") || "Are you sure?";
      if (!window.confirm(message)) event.preventDefault();
    });
  });

  // 4. Custom produce input toggle (Upload page)
  const produceSelect = document.getElementById("produce_name");
  const customWrap = document.getElementById("customProduceWrap");
  const customInput = document.getElementById("custom_produce");
  if (produceSelect && customWrap) {
    const syncCustomField = () => {
      const show = produceSelect.value === "__other__";
      customWrap.style.display = show ? "block" : "none";
      if (customInput) customInput.required = show;
    };
    produceSelect.addEventListener("change", syncCustomField);
    syncCustomField();
  }

  // 5. Drag-and-drop upload preview + client-side validation
  const dropzone = document.getElementById("dropzone");
  const fileInput = document.getElementById("imageInput");
  const previewBox = document.getElementById("previewBox");
  const previewImg = document.getElementById("previewImg");
  const previewName = document.getElementById("previewName");
  const previewSize = document.getElementById("previewSize");
  const clearBtn = document.getElementById("clearFileBtn");
  const clientError = document.getElementById("clientUploadError");
  const uploadForm = document.getElementById("uploadForm");
  const submitBtn = document.getElementById("uploadSubmitBtn");

  const MAX_BYTES = 5 * 1024 * 1024;
  const ALLOWED_TYPES = ["image/jpeg", "image/png", "image/webp"];
  const ALLOWED_EXTS = [".jpg", ".jpeg", ".png", ".webp"];

  const showClientError = (msg) => {
    if (!clientError) return;
    clientError.textContent = msg;
    clientError.style.display = msg ? "flex" : "none";
  };

  const resetPreview = () => {
    if (fileInput) fileInput.value = "";
    if (previewBox) previewBox.classList.remove("visible");
    if (previewImg) previewImg.src = "";
    showClientError("");
  };

  const formatBytes = (bytes) => {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
  };

  const validateAndPreviewFile = (file) => {
    showClientError("");
    if (!file) {
      resetPreview();
      return false;
    }
    const lowerName = file.name.toLowerCase();
    const hasAllowedExt = ALLOWED_EXTS.some((ext) => lowerName.endsWith(ext));
    const hasAllowedMime = !file.type || ALLOWED_TYPES.includes(file.type);
    if (!hasAllowedExt || !hasAllowedMime) {
      resetPreview();
      showClientError("Invalid file format. Please choose a JPG, JPEG, PNG, or WEBP image.");
      return false;
    }
    if (file.size === 0) {
      resetPreview();
      showClientError("The selected file is empty. Please choose a valid photo.");
      return false;
    }
    if (file.size > MAX_BYTES) {
      resetPreview();
      showClientError(`File is too large (${formatBytes(file.size)}). Maximum allowed size is 5 MB.`);
      return false;
    }
    if (previewName) previewName.textContent = file.name;
    if (previewSize) previewSize.textContent = formatBytes(file.size);
    const reader = new FileReader();
    reader.onload = (e) => {
      if (previewImg && e.target && typeof e.target.result === "string") {
        previewImg.src = e.target.result;
      }
      if (previewBox) previewBox.classList.add("visible");
    };
    reader.readAsDataURL(file);
    return true;
  };

  if (dropzone && fileInput) {
    dropzone.addEventListener("click", () => fileInput.click());
    dropzone.addEventListener("keydown", (event) => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        fileInput.click();
      }
    });
    fileInput.addEventListener("change", () => {
      validateAndPreviewFile(fileInput.files && fileInput.files[0]);
    });
    ["dragenter", "dragover"].forEach((evtName) => {
      dropzone.addEventListener(evtName, (event) => {
        event.preventDefault();
        event.stopPropagation();
        dropzone.classList.add("dragover");
      });
    });
    ["dragleave", "drop"].forEach((evtName) => {
      dropzone.addEventListener(evtName, (event) => {
        event.preventDefault();
        event.stopPropagation();
        dropzone.classList.remove("dragover");
      });
    });
    dropzone.addEventListener("drop", (event) => {
      const files = event.dataTransfer && event.dataTransfer.files;
      if (!files || files.length === 0) return;
      const file = files[0];
      if (validateAndPreviewFile(file)) {
        try {
          const dt = new DataTransfer();
          dt.items.add(file);
          fileInput.files = dt.files;
        } catch (_err) {
          showClientError("Your browser blocked drag-and-drop. Please click to browse for the file.");
        }
      }
    });
  }

  if (clearBtn) {
    clearBtn.addEventListener("click", (event) => {
      event.stopPropagation();
      resetPreview();
    });
  }

  if (uploadForm && fileInput) {
    uploadForm.addEventListener("submit", (event) => {
      const file = fileInput.files && fileInput.files[0];
      if (!file) {
        event.preventDefault();
        showClientError("Please select a fruit or vegetable image before analyzing.");
        return;
      }
      if (!validateAndPreviewFile(file)) {
        event.preventDefault();
        return;
      }
      if (submitBtn) {
        submitBtn.disabled = true;
        submitBtn.textContent = "Validating & Analyzing...";
      }
      setScanning(true, "Validating produce image & running AI freshness inspection...");
    });
  }

  // 6. Password match feedback on registration
  const passwordInput = document.getElementById("reg_password");
  const confirmInput = document.getElementById("reg_confirm_password");
  const matchHint = document.getElementById("passwordMatchHint");
  if (passwordInput && confirmInput && matchHint) {
    const checkMatch = () => {
      if (!confirmInput.value) {
        matchHint.textContent = "";
        return;
      }
      if (passwordInput.value === confirmInput.value) {
        matchHint.textContent = "Passwords match.";
        matchHint.style.color = "#15803d";
      } else {
        matchHint.textContent = "Passwords do not match yet.";
        matchHint.style.color = "#991b1b";
      }
    };
    passwordInput.addEventListener("input", checkMatch);
    confirmInput.addEventListener("input", checkMatch);
  }

  // 7. Live Camera Detection (getUserMedia + /api/analyze)
  const cameraApp = document.getElementById("cameraApp");
  if (cameraApp) {
    const videoEl = document.getElementById("cameraVideo");
    const canvasEl = document.getElementById("cameraCanvas");
    const snapshotEl = document.getElementById("cameraSnapshot");
    const placeholderEl = document.getElementById("cameraPlaceholder");
    const guideEl = document.getElementById("cameraGuide");
    const statusPillEl = document.getElementById("cameraStatusPill");
    const statusTextEl = document.getElementById("cameraStatusText");
    const alertEl = document.getElementById("cameraAlert");
    const resultEl = document.getElementById("cameraResult");

    const startBtn = document.getElementById("startCameraBtn");
    const captureBtn = document.getElementById("captureBtn");
    const retakeBtn = document.getElementById("retakeBtn");
    const analyzeBtn = document.getElementById("analyzeCaptureBtn");
    const switchBtn = document.getElementById("switchCameraBtn");
    const stopBtn = document.getElementById("stopCameraBtn");
    const hintSelect = document.getElementById("cameraProduceHint");

    const apiUrl = cameraApp.getAttribute("data-analyze-url");
    const csrfToken = cameraApp.getAttribute("data-csrf-token");

    let activeStream = null;
    let capturedBlob = null;
    let facingMode = "environment"; // Prefer rear camera on mobile devices

    const showCameraAlert = (msg, kind = "error") => {
      if (!alertEl) return;
      if (!msg) {
        alertEl.style.display = "none";
        alertEl.textContent = "";
        return;
      }
      alertEl.className = `alert alert-${kind} mb-2`;
      alertEl.textContent = msg;
      alertEl.style.display = "flex";
    };

    const stopCameraStream = () => {
      if (activeStream) {
        activeStream.getTracks().forEach((track) => track.stop());
        activeStream = null;
      }
      if (videoEl) {
        videoEl.srcObject = null;
        videoEl.classList.remove("visible");
      }
      if (guideEl) guideEl.classList.remove("visible");
      if (statusPillEl) statusPillEl.classList.remove("visible");
      if (startBtn) startBtn.disabled = false;
      if (captureBtn) captureBtn.disabled = true;
      if (switchBtn) switchBtn.disabled = true;
      if (stopBtn) stopBtn.disabled = true;
      if (!capturedBlob && placeholderEl) {
        placeholderEl.style.display = "block";
      }
    };

    const startCamera = async () => {
      showCameraAlert("");
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        showCameraAlert(
          "Camera access is not supported in this browser or context. Use HTTPS or http://127.0.0.1:5000 on a modern browser.",
          "error"
        );
        return;
      }

      stopCameraStream();
      capturedBlob = null;
      if (snapshotEl) snapshotEl.classList.remove("visible");
      if (retakeBtn) retakeBtn.style.display = "none";
      if (analyzeBtn) analyzeBtn.style.display = "none";

      try {
        const constraints = {
          audio: false,
          video: {
            facingMode: { ideal: facingMode },
            width: { ideal: 1280 },
            height: { ideal: 720 },
          },
        };
        activeStream = await navigator.mediaDevices.getUserMedia(constraints);
        if (videoEl) {
          videoEl.srcObject = activeStream;
          await videoEl.play();
          videoEl.classList.add("visible");
        }
        if (placeholderEl) placeholderEl.style.display = "none";
        if (guideEl) guideEl.classList.add("visible");
        if (statusPillEl) statusPillEl.classList.add("visible");
        if (statusTextEl) statusTextEl.textContent = "Live Camera Active";

        if (startBtn) startBtn.disabled = true;
        if (captureBtn) captureBtn.disabled = false;
        if (switchBtn) switchBtn.disabled = false;
        if (stopBtn) stopBtn.disabled = false;
      } catch (err) {
        const name = (err && err.name) || "";
        if (name === "NotAllowedError" || name === "PermissionDeniedError") {
          showCameraAlert(
            "Camera permission was denied. Please allow camera access in your browser settings and click Start Camera again.",
            "error"
          );
        } else if (name === "NotFoundError" || name === "DevicesNotFoundError") {
          showCameraAlert(
            "No camera device was detected on this computer or phone. You can still upload a photo from the Upload page.",
            "warning"
          );
        } else if (name === "NotReadableError" || name === "TrackStartError") {
          showCameraAlert(
            "Your camera is currently in use by another application. Close other camera apps and try again.",
            "warning"
          );
        } else {
          showCameraAlert(
            `Unable to start camera (${name || "unknown error"}). Please ensure HTTPS or localhost is used.`,
            "error"
          );
        }
      }
    };

    const captureFrame = () => {
      if (!activeStream || !videoEl || !canvasEl) return;
      showCameraAlert("");
      const width = videoEl.videoWidth || 640;
      const height = videoEl.videoHeight || 480;
      canvasEl.width = width;
      canvasEl.height = height;
      const ctx = canvasEl.getContext("2d");
      ctx.drawImage(videoEl, 0, 0, width, height);

      canvasEl.toBlob(
        (blob) => {
          if (!blob) {
            showCameraAlert("Failed to capture image from camera. Please try again.");
            return;
          }
          capturedBlob = blob;
          if (snapshotEl) {
            snapshotEl.src = canvasEl.toDataURL("image/jpeg", 0.92);
            snapshotEl.classList.add("visible");
          }
          if (videoEl) videoEl.classList.remove("visible");
          if (guideEl) guideEl.classList.remove("visible");
          if (statusTextEl) statusTextEl.textContent = "Snapshot Ready";
          if (captureBtn) captureBtn.style.display = "none";
          if (retakeBtn) retakeBtn.style.display = "inline-flex";
          if (analyzeBtn) analyzeBtn.style.display = "inline-flex";
        },
        "image/jpeg",
        0.92
      );
    };

    const retakeFrame = () => {
      capturedBlob = null;
      showCameraAlert("");
      if (snapshotEl) {
        snapshotEl.classList.remove("visible");
        snapshotEl.src = "";
      }
      if (activeStream && videoEl) {
        videoEl.classList.add("visible");
        if (guideEl) guideEl.classList.add("visible");
        if (statusTextEl) statusTextEl.textContent = "Live Camera Active";
      } else {
        startCamera();
      }
      if (captureBtn) captureBtn.style.display = "inline-flex";
      if (retakeBtn) retakeBtn.style.display = "none";
      if (analyzeBtn) analyzeBtn.style.display = "none";
    };

    const renderCameraErrorResult = (message, code) => {
      if (!resultEl) return;
      resultEl.innerHTML = `
        <div class="alert alert-error" role="alert" style="margin-bottom: 1rem;">
          <div>
            <strong>Image Rejected</strong><br />
            <span>${escapeHtml(message)}</span>
          </div>
        </div>
        <p class="text-muted text-sm mb-0">
          ${code === "not_produce"
            ? "FreshVision AI only analyzes fruits and vegetables. Unrelated objects, people, animals, vehicles, and buildings are blocked automatically."
            : "Try holding the fruit or vegetable centered in bright, even light and recapture a sharper frame."}
        </p>
      `;
    };

    const renderCameraSuccessResult = (data) => {
      if (!resultEl) return;
      const clsKey =
        data.classification === "Fresh"
          ? "fresh"
          : data.classification === "Moderate"
          ? "moderate"
          : "spoiled";
      const probs = data.class_probs || {};
      const tips = Array.isArray(data.storage_tips) ? data.storage_tips : [];
      const obs = Array.isArray(data.observations) ? data.observations : [];

      resultEl.innerHTML = `
        <div style="display:flex;align-items:center;gap:0.5rem;flex-wrap:wrap;margin-bottom:0.75rem;">
          <span class="badge badge-${clsKey} badge-lg">${escapeHtml(data.classification)}</span>
          <span class="badge badge-ai">AI Vision</span>
          <span class="badge badge-camera">Live Camera</span>
        </div>

        <h3 style="margin-bottom:0.2rem;">${escapeHtml(data.detected_food)}
          <span class="text-muted text-sm" style="font-weight:500;">(${escapeHtml(data.food_category)}, ${escapeHtml(data.food_confidence)}% match)</span>
        </h3>
        <p class="text-muted text-sm mb-2">${escapeHtml(data.analysis_summary)}</p>

        <div class="confidence-box" style="margin:0.85rem 0;">
          <div class="confidence-header">
            <strong class="text-sm">AI Freshness Confidence</strong>
            <strong style="font-size:1.3rem;">${escapeHtml(data.confidence)}%</strong>
          </div>
          <div class="prob-row">
            <div class="prob-label-line"><span>Fresh</span><span>${escapeHtml(probs.Fresh ?? 0)}%</span></div>
            <div class="meter-track"><div class="meter-fill fresh" style="width:${Number(probs.Fresh ?? 0)}%;"></div></div>
          </div>
          <div class="prob-row">
            <div class="prob-label-line"><span>Moderate</span><span>${escapeHtml(probs.Moderate ?? 0)}%</span></div>
            <div class="meter-track"><div class="meter-fill moderate" style="width:${Number(probs.Moderate ?? 0)}%;"></div></div>
          </div>
          <div class="prob-row">
            <div class="prob-label-line"><span>Visibly Spoiled</span><span>${escapeHtml(probs["Visibly Spoiled"] ?? 0)}%</span></div>
            <div class="meter-track"><div class="meter-fill spoiled" style="width:${Number(probs["Visibly Spoiled"] ?? 0)}%;"></div></div>
          </div>
        </div>

        <div class="shelf-life-box" style="margin-top:0.75rem;">
          <strong class="text-sm">Estimated Shelf Life</strong>
          <span class="text-sm">${escapeHtml(data.shelf_life_estimate)}</span>
        </div>

        <div class="rec-box" style="margin-top:0.85rem;">
          <h3>Storage Recommendations</h3>
          <ul class="tips-list mb-0">
            ${tips.slice(0, 3).map((t) => `<li>${escapeHtml(t)}</li>`).join("")}
          </ul>
        </div>

        ${obs.length ? `
          <h4 class="mt-2 mb-0" style="font-size:0.9rem;">Key Observations</h4>
          <ul class="tips-list mt-1 mb-0">
            ${obs.slice(0, 3).map((o) => `<li>${escapeHtml(o)}</li>`).join("")}
          </ul>
        ` : ""}

        <div class="action-row">
          <a href="${escapeHtml(data.result_url)}" class="btn btn-primary btn-sm">Full Details</a>
          <a href="${escapeHtml(data.report_url)}" class="btn btn-secondary btn-sm">Download Report</a>
        </div>
      `;
    };

    const analyzeCapture = async () => {
      if (!capturedBlob) {
        showCameraAlert("Please capture a photo first.");
        return;
      }
      showCameraAlert("");
      if (analyzeBtn) analyzeBtn.disabled = true;
      setScanning(true, "Validating captured frame & running AI freshness inspection...");

      try {
        const formData = new FormData();
        formData.append("image", capturedBlob, "camera_capture.jpg");
        formData.append("source_type", "camera");
        formData.append("produce_name", hintSelect ? hintSelect.value : "Auto-detect (AI)");

        const response = await fetch(apiUrl, {
          method: "POST",
          headers: { "X-CSRF-Token": csrfToken },
          body: formData,
          credentials: "same-origin",
        });

        const payload = await response.json().catch(() => ({
          ok: false,
          error: "Unexpected server response while analyzing capture.",
        }));

        if (!response.ok || !payload.ok) {
          showCameraAlert(payload.error || "Unable to analyze the captured image.", "error");
          renderCameraErrorResult(payload.error || "Image validation failed.", payload.code);
        } else {
          showCameraAlert(
            `Detected ${payload.result.detected_food} — ${payload.result.classification} (${payload.result.confidence}% AI confidence).`,
            "success"
          );
          renderCameraSuccessResult(payload.result);
        }
      } catch (_err) {
        showCameraAlert("Network error while contacting the server. Please try again.", "error");
      } finally {
        setScanning(false);
        if (analyzeBtn) analyzeBtn.disabled = false;
      }
    };

    if (startBtn) startBtn.addEventListener("click", startCamera);
    if (captureBtn) captureBtn.addEventListener("click", captureFrame);
    if (retakeBtn) retakeBtn.addEventListener("click", retakeFrame);
    if (analyzeBtn) analyzeBtn.addEventListener("click", analyzeCapture);
    if (stopBtn) {
      stopBtn.addEventListener("click", () => {
        stopCameraStream();
        if (captureBtn) captureBtn.style.display = "inline-flex";
        if (retakeBtn) retakeBtn.style.display = "none";
        if (analyzeBtn) analyzeBtn.style.display = "none";
        capturedBlob = null;
        if (snapshotEl) snapshotEl.classList.remove("visible");
        if (placeholderEl) placeholderEl.style.display = "block";
        showCameraAlert("Camera stopped.", "info");
      });
    }
    if (switchBtn) {
      switchBtn.addEventListener("click", () => {
        facingMode = facingMode === "environment" ? "user" : "environment";
        startCamera();
      });
    }

    // Always release the camera stream when leaving or hiding the page.
    window.addEventListener("beforeunload", stopCameraStream);
    document.addEventListener("visibilitychange", () => {
      if (document.hidden && activeStream) stopCameraStream();
    });
  }
});
