/* MediGuide AI Interactive Frontend Scripts */

document.addEventListener("DOMContentLoaded", () => {
    // 1. Demo credentials quick-fill on Login page
    const demoFillBtn = document.getElementById("fillDemoUserBtn");
    if (demoFillBtn) {
        demoFillBtn.addEventListener("click", () => {
            const emailInput = document.getElementById("loginEmail");
            const passInput = document.getElementById("loginPassword");
            if (emailInput && passInput) {
                emailInput.value = "demo@mediguide.local";
                passInput.value = "DemoPass123!";
            }
        });
    }

    // 2. Symptom Checker clear button & selected count
    const symptomCheckboxes = document.querySelectorAll(".symptom-chip-input");
    const selectedCounter = document.getElementById("selectedSymptomCount");
    const clearSymptomsBtn = document.getElementById("clearSymptomsBtn");

    function updateSymptomCounter() {
        if (!selectedCounter) return;
        const count = document.querySelectorAll(".symptom-chip-input:checked").length;
        selectedCounter.textContent = count;
    }

    if (symptomCheckboxes.length > 0) {
        symptomCheckboxes.forEach((cb) => cb.addEventListener("change", updateSymptomCounter));
        updateSymptomCounter();
    }

    if (clearSymptomsBtn) {
        clearSymptomsBtn.addEventListener("click", () => {
            symptomCheckboxes.forEach((cb) => (cb.checked = false));
            const freeText = document.getElementById("freeTextSymptoms");
            if (freeText) freeText.value = "";
            updateSymptomCounter();
        });
    }

    // 3. Load Sample Lab Reports via API
    const sampleButtons = document.querySelectorAll("[data-sample-report]");
    sampleButtons.forEach((btn) => {
        btn.addEventListener("click", async () => {
            const key = btn.getAttribute("data-sample-report");
            try {
                const resp = await fetch(`/api/sample-lab-report/${encodeURIComponent(key)}`);
                if (!resp.ok) return;
                const data = await resp.json();
                const titleInput = document.getElementById("reportTitleInput");
                const rawTextInput = document.getElementById("rawLabTextInput");
                if (titleInput) titleInput.value = data.title || "Sample Lab Report";
                if (rawTextInput) rawTextInput.value = data.content || "";
            } catch (err) {
                console.error("Failed to load sample report:", err);
            }
        });
    });

    // 4. Online Consultation Video Integration Placeholder Modal
    const videoButtons = document.querySelectorAll("[data-open-video-room]");
    const videoModalEl = document.getElementById("videoPlaceholderModal");
    if (videoButtons.length > 0 && videoModalEl && typeof bootstrap !== "undefined") {
        const videoModal = new bootstrap.Modal(videoModalEl);
        const roomCodeEl = document.getElementById("modalRoomCode");
        const doctorNameEl = document.getElementById("modalDoctorName");
        const slotEl = document.getElementById("modalSlotInfo");
        const micToggleBtn = document.getElementById("toggleMicBtn");
        const camToggleBtn = document.getElementById("toggleCamBtn");
        const camStatusEl = document.getElementById("camPreviewStatus");

        let micOn = true;
        let camOn = true;

        videoButtons.forEach((btn) => {
            btn.addEventListener("click", () => {
                if (roomCodeEl) roomCodeEl.textContent = btn.getAttribute("data-room-code") || "MG-DEMO";
                if (doctorNameEl) doctorNameEl.textContent = btn.getAttribute("data-doctor-name") || "Sample Doctor";
                if (slotEl) slotEl.textContent = btn.getAttribute("data-slot-info") || "";
                videoModal.show();
            });
        });

        if (micToggleBtn) {
            micToggleBtn.addEventListener("click", () => {
                micOn = !micOn;
                micToggleBtn.innerHTML = micOn
                    ? '<i class="bi bi-mic-fill me-1"></i> Mic On (Demo)'
                    : '<i class="bi bi-mic-mute-fill me-1"></i> Mic Muted';
                micToggleBtn.classList.toggle("btn-outline-light", micOn);
                micToggleBtn.classList.toggle("btn-warning", !micOn);
            });
        }

        if (camToggleBtn && camStatusEl) {
            camToggleBtn.addEventListener("click", () => {
                camOn = !camOn;
                camToggleBtn.innerHTML = camOn
                    ? '<i class="bi bi-camera-video-fill me-1"></i> Camera On (Demo)'
                    : '<i class="bi bi-camera-video-off-fill me-1"></i> Camera Off';
                camStatusEl.textContent = camOn ? "Camera Preview (Simulated)" : "Camera Off";
            });
        }
    }
});

// 5. Google Maps API callback for Doctor Finder (used when GOOGLE_MAPS_API_KEY is set)
window.initMediGuideMap = function () {
    const mapContainer = document.getElementById("googleMapCanvas");
    if (!mapContainer || typeof google === "undefined" || !google.maps) return;

    let doctors = [];
    try {
        doctors = JSON.parse(mapContainer.getAttribute("data-doctors") || "[]");
    } catch (e) {
        doctors = [];
    }

    const defaultCenter = doctors.length > 0
        ? { lat: Number(doctors[0].lat), lng: Number(doctors[0].lng) }
        : { lat: 12.9716, lng: 77.5946 };

    const map = new google.maps.Map(mapContainer, {
        zoom: doctors.length === 1 ? 13 : 5,
        center: defaultCenter,
    });

    const infoWindow = new google.maps.InfoWindow();
    const bounds = new google.maps.LatLngBounds();

    doctors.forEach((doc) => {
        const pos = { lat: Number(doc.lat), lng: Number(doc.lng) };
        const marker = new google.maps.Marker({
            position: pos,
            map,
            title: doc.name,
        });
        bounds.extend(pos);
        marker.addListener("click", () => {
            infoWindow.setContent(
                `<div style="min-width:190px">
                    <strong>${doc.name}</strong><br>
                    <span>${doc.specialization}</span><br>
                    <small>${doc.hospital_clinic}<br>${doc.city}</small>
                </div>`
            );
            infoWindow.open(map, marker);
        });
    });

    if (doctors.length > 1) {
        map.fitBounds(bounds);
    }
};
