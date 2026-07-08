document.addEventListener("DOMContentLoaded", function () {
    const startBtn = document.getElementById("startBtn");
    const recordBtn = document.getElementById("recordBtn");
    const ringProgress = document.getElementById("ringProgress");
    const recordLabel = document.getElementById("recordLabel");
    const visualBars = document.querySelector(".visual-bars");
    const progressContainer = document.getElementById("progressContainer");
    const progressFill = document.getElementById("progressFill");
    const progressText = document.getElementById("progressText");
    const resultSection = document.getElementById("resultSection");
    const resultCard = document.querySelector(".result-card");
    const errorCard = document.getElementById("errorCard");
    const resultTitle = document.getElementById("resultTitle");
    const resultArtist = document.getElementById("resultArtist");
    const confidenceText = document.getElementById("confidenceText");
    const matchCount = document.getElementById("matchCount");
    const errorMessage = document.getElementById("errorMessage");
    const identifyAnotherBtn = document.getElementById("identifyAnotherBtn");
    const retryBtn = document.getElementById("retryBtn");
    const uploadZone = document.getElementById("uploadZone");
    const fileInput = document.getElementById("fileInput");

    const circumference = 226;
    let isRecording = false;
    let pollInterval = null;
    let progressInterval = null;

    function resetUI() {
        resultSection.style.display = "none";
        errorCard.style.display = "none";
        resultCard.style.display = "block";
        isRecording = false;
        recordBtn.classList.remove("recording");
        visualBars.classList.remove("active");
        progressContainer.style.display = "none";
        ringProgress.style.strokeDashoffset = circumference;
        progressFill.style.width = "0%";
        recordLabel.textContent = "Record";
        startBtn.disabled = false;
        startBtn.innerHTML = `
            <svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor">
                <circle cx="12" cy="12" r="6"/>
            </svg>
            Start Recording
        `;
        if (pollInterval) clearInterval(pollInterval);
        if (progressInterval) clearInterval(progressInterval);
    }

    function showError(msg) {
        resultCard.style.display = "none";
        errorCard.style.display = "block";
        resultSection.style.display = "block";
        errorMessage.textContent = msg || "No matching song found. Try recording again with clearer audio.";
    }

    function showMatch(data) {
        errorCard.style.display = "none";
        resultCard.style.display = "block";
        resultSection.style.display = "block";
        resultTitle.textContent = data.title;
        resultArtist.textContent = data.artist;
        confidenceText.textContent = data.confidence + "%";
        matchCount.textContent = data.match_count + " matches";
    }

    function startPolling() {
        if (pollInterval) clearInterval(pollInterval);
        if (progressInterval) clearInterval(progressInterval);
        
        let progress = 0;
        const total = 100;

        // Progress ring updates smoothly over 10 seconds (100 steps * 100ms)
        progressInterval = setInterval(function () {
            progress += 1;
            if (progress > total) progress = total;
            const offset = circumference - (circumference * progress) / total;
            ringProgress.style.strokeDashoffset = offset;
            progressFill.style.width = progress + "%";
            progressText.textContent = progress + "%";
            
            if(progress >= total) {
                clearInterval(progressInterval);
            }
        }, 100);

        pollInterval = setInterval(function () {
            fetch("/api/identify/result")
                .then(function (r) { return r.json(); })
                .then(function (data) {
                    if (data.status === "recording") {
                        return;
                    }
                    clearInterval(pollInterval);
                    clearInterval(progressInterval);
                    pollInterval = null;
                    
                    startBtn.disabled = false;
                    isRecording = false;
                    recordBtn.classList.remove("recording");
                    visualBars.classList.remove("active");
                    recordLabel.textContent = "Record";
                    startBtn.innerHTML = `
                        <svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor">
                            <circle cx="12" cy="12" r="6"/>
                        </svg>
                        Start Recording
                    `;
                    if (data.status === "success") {
                        showMatch(data.match);
                    } else {
                        showError(data.message);
                    }
                })
                .catch(function () {
                    clearInterval(pollInterval);
                    clearInterval(progressInterval);
                    pollInterval = null;
                    startBtn.disabled = false;
                    showError("An error occurred while identifying the song.");
                });
        }, 500);
    }

    startBtn.addEventListener("click", function () {
        if (isRecording) return;
        isRecording = true;
        startBtn.disabled = true;
        startBtn.innerHTML = '<span class="spinner"></span> Recording...';
        recordBtn.classList.add("recording");
        visualBars.classList.add("active");
        recordLabel.textContent = "10s";
        ringProgress.style.strokeDashoffset = circumference;
        progressContainer.style.display = "flex";
        progressFill.style.width = "0%";
        progressText.textContent = "0%";

        resultSection.style.display = "none";
        errorCard.style.display = "none";

        fetch("/api/identify/record", { method: "POST" })
            .then(function (r) { return r.json(); })
            .then(function (data) {
                if (data.status === "recording") {
                    startPolling();
                } else {
                    startBtn.disabled = false;
                    isRecording = false;
                    showError(data.message || "Failed to start recording.");
                }
            })
            .catch(function () {
                startBtn.disabled = false;
                isRecording = false;
                showError("Failed to connect to server.");
            });
    });

    identifyAnotherBtn.addEventListener("click", resetUI);
    retryBtn.addEventListener("click", function () {
        resetUI();
        startBtn.click();
    });

    uploadZone.addEventListener("click", function () {
        fileInput.click();
    });

    uploadZone.addEventListener("dragover", function (e) {
        e.preventDefault();
        uploadZone.classList.add("dragover");
    });

    uploadZone.addEventListener("dragleave", function () {
        uploadZone.classList.remove("dragover");
    });

    uploadZone.addEventListener("drop", function (e) {
        e.preventDefault();
        uploadZone.classList.remove("dragover");
        if (e.dataTransfer.files.length > 0) {
            fileInput.files = e.dataTransfer.files;
            uploadFile(e.dataTransfer.files[0]);
        }
    });

    fileInput.addEventListener("change", function () {
        if (fileInput.files.length > 0) {
            uploadFile(fileInput.files[0]);
        }
    });

    function uploadFile(file) {
        if (!file.type.startsWith("audio/")) {
            showError("Please select an audio file.");
            return;
        }
        uploadZone.classList.add("uploading");
        uploadZone.querySelector("p").textContent = "Uploading & analyzing...";
        var formData = new FormData();
        formData.append("file", file);
        fetch("/api/identify/upload", { method: "POST", body: formData })
            .then(function (r) { return r.json(); })
            .then(function (data) {
                uploadZone.classList.remove("uploading");
                uploadZone.querySelector("p").innerHTML = 'Drag & drop or <span>browse</span> an audio file';
                if (data.status === "success") {
                    showMatch(data.match);
                } else {
                    showError(data.message);
                }
            })
            .catch(function () {
                uploadZone.classList.remove("uploading");
                uploadZone.querySelector("p").innerHTML = 'Drag & drop or <span>browse</span> an audio file';
                showError("Upload failed. Please try again.");
            });
    }
});