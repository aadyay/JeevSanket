
const API_BASE_URL = window.location.origin;

const TOKEN_KEY = "jeevsanket_token";
const OFFLINE_QUEUE_KEY = "jeevsanket_offline_queue";

// -------------------------
// Authentication and tokens
// -------------------------

function saveToken(token) {
    localStorage.setItem(TOKEN_KEY, token);
}

function getToken() {
    return localStorage.getItem(TOKEN_KEY);
}

function clearToken() {
    localStorage.removeItem(TOKEN_KEY);
}

function logout() {
    clearToken();
    window.location.href = "/static/login.html";
}

// -------------------------
// Offline request handling
// -------------------------

function getOfflineQueue() {
    try {
        return JSON.parse(localStorage.getItem(OFFLINE_QUEUE_KEY)) || [];
    } catch {
        return [];
    }
}

function saveOfflineRequest(endpoint, options) {
    const queue = getOfflineQueue();

    queue.push({
        endpoint,
        method: options.method || "GET",
        body: options.body || null,
        created_at: new Date().toISOString(),
    });

    localStorage.setItem(OFFLINE_QUEUE_KEY, JSON.stringify(queue));
}

async function flushOfflineQueue() {
    const queue = getOfflineQueue();

    if (!queue.length || !getToken()) return;

    const remaining = [];

    for (let i = 0; i < queue.length; i++) {
        const item = queue[i];

        try {
            await request(item.endpoint, {
                method: item.method,
                body: item.body,
            }, false);
        } catch (error) {
            // Keep requests that failed because the network is unavailable.
            if (error.name === "TypeError") {
                remaining.push(...queue.slice(i));
                break;
            }

            // Server errors are not automatically retried.
            console.error("Offline request could not be replayed:", error);
        }
    }

    localStorage.setItem(OFFLINE_QUEUE_KEY, JSON.stringify(remaining));
}

// -------------------------
// Reusable API request
// -------------------------

async function request(endpoint, options = {}, allowOfflineQueue = false) {
    const token = getToken();

    const headers = {
        ...options.headers,
    };

    const isFormData = options.body instanceof FormData;

    if (options.body && !isFormData) {
        headers["Content-Type"] = "application/json";
    }

    if (token) {
        headers["Authorization"] = `Bearer ${token}`;
    }

    try {
        const response = await fetch(`${API_BASE_URL}${endpoint}`, {
            ...options,
            headers,
        });

        const text = await response.text();

        let data = {};

        if (text) {
            try {
                data = JSON.parse(text);
            } catch {
                data = { detail: text };
            }
        }

        if (!response.ok) {
            throw new Error(data.detail || "Something went wrong.");
        }

        return data;
    } catch (error) {
        // Save only the three operations specified for offline retry.
        if (allowOfflineQueue && error.name === "TypeError") {
            saveOfflineRequest(endpoint, options);

            return {
                offline: true,
                queued: true,
                message: "Saved offline. Will send when the connection returns.",
            };
        }

        throw error;
    }
}

// -------------------------
// Authentication endpoints
// -------------------------

async function login(username, password) {
    const data = await request("/login", {
        method: "POST",
        body: JSON.stringify({ username, password }),
    });

    saveToken(data.access_token);

    return data.user;
}

async function getRole() {
    const user = await request("/me");
    return user.role;
}

async function getCurrentUser() {
    return await request("/me");
}

async function requireRole(allowedRoles) {
    try {
        const user = await getCurrentUser();

        if (!allowedRoles.includes(user.role)) {
            window.location.href = "/static/login.html";
            return false;
        }

        return true;
    } catch {
        logout();
        return false;
    }
}

// -------------------------
// Village endpoints
// -------------------------

async function getVillages() {
    return await request("/villages");
}

// -------------------------
// Animal endpoints
// -------------------------

async function createAnimal(animalData) {
    return await request("/animals", {
        method: "POST",
        body: JSON.stringify(animalData),
    });
}

async function getAnimal(animalId) {
    return await request(`/animals/${encodeURIComponent(animalId)}`);
}

async function linkTag(animalId, tagId) {
    return await request(`/animals/${encodeURIComponent(animalId)}/link-tag`, {
        method: "POST",
        body: JSON.stringify({ tag_id: tagId }),
    });
}

async function getAnimalHistory(animalId) {
    return await request(`/animals/${encodeURIComponent(animalId)}/history`);
}

function claimPdfUrl(animalId) {
    return `${API_BASE_URL}/animals/${encodeURIComponent(animalId)}/claim-pdf`;
}
async function getAnimals() {
    return await request("/animals");
}
// -------------------------
// Farmer intake and case endpoints
// -------------------------

async function intake(text, animalId = null, villageId = null, language = "en") {
    return await request("/intake", {
        method: "POST",
        body: JSON.stringify({
            text,
            animal_id: animalId,
            village_id: villageId,
            language,
        }),
    }, true);
}

async function confirmCase(caseId, symptoms, modifiers = []) {
    return await request(`/cases/${encodeURIComponent(caseId)}/confirm`, {
        method: "POST",
        body: JSON.stringify({ symptoms, modifiers }),
    }, true);
}

async function getCase(caseId) {
    return await request(`/cases/${encodeURIComponent(caseId)}`);
}

async function familyConfirm(caseId, visited) {
    return await request(`/cases/${encodeURIComponent(caseId)}/family-confirm`, {
        method: "POST",
        body: JSON.stringify({ visited }),
    }, true);
}

// -------------------------
// Paravet endpoints
// -------------------------

async function getQueue() {
    return await request("/paravet/queue");
}

async function acknowledgeCase(caseId) {
    return await request(`/cases/${encodeURIComponent(caseId)}/acknowledge`, {
        method: "POST",
    });
}

async function visitDone(caseId) {
    return await request(`/cases/${encodeURIComponent(caseId)}/visit-done`, {
        method: "POST",
    });
}

async function needsVet(caseId) {
    return await request(`/cases/${encodeURIComponent(caseId)}/needs-vet`, {
        method: "POST",
    });
}

async function needsTransport(caseId) {
    return await request(`/cases/${encodeURIComponent(caseId)}/needs-transport`, {
        method: "POST",
    });
}

// -------------------------
// Notification endpoints
// -------------------------

async function getNotifications() {
    return await request("/notifications");
}

async function acknowledgeNotification(notificationId) {
    return await request(`/notifications/${encodeURIComponent(notificationId)}/ack`, {
        method: "POST",
    });
}

// -------------------------
// Photo upload
// -------------------------

async function uploadPhoto(caseId, file) {
    const formData = new FormData();
    formData.append("file", file);

    return await request(`/cases/${encodeURIComponent(caseId)}/photo`, {
        method: "POST",
        body: formData,
    });
}

async function getCasePhoto(caseId) {
    const token = getToken();

    const response = await fetch(
        `${API_BASE_URL}/cases/${encodeURIComponent(caseId)}/photo`,
        {
            headers: token
                ? { Authorization: `Bearer ${token}` }
                : {},
        }
    );

    if (response.status === 404) return null;

    if (!response.ok) {
        throw new Error("Could not load case photo.");
    }

    return URL.createObjectURL(await response.blob());
}

// -------------------------
// Reminder endpoints
// -------------------------

async function getReminders() {
    return await request("/me/reminders");
}

// -------------------------
// Union dashboard endpoints
// -------------------------

async function getUnionCases() {
    return await request("/union/cases");
}

async function getUnionAlerts() {
    return await request("/union/alerts");
}

async function getUnionPayouts() {
    return await request("/union/payouts");
}

async function approvePayout(payoutId) {
    return await request(`/union/payouts/${encodeURIComponent(payoutId)}/approve`, {
        method: "POST",
    });
}

async function getUnionRoi() {
    return await request("/union/roi");
}

async function getUnionBenchmarks() {
    return await request("/union/benchmarks");
}

// -------------------------
// Demo controls
// -------------------------

async function seedOutbreak() {
    return await request("/demo/seed-outbreak", {
        method: "POST",
    });
}

async function fastForward(days) {
    return await request("/demo/fastforward", {
        method: "POST",
        body: JSON.stringify({ days }),
    });
}

async function resetDemo() {
    return await request("/demo/reset", {
        method: "POST",
    });
}

// -------------------------
// Expose functions to HTML pages
// -------------------------

window.JeevSanketAPI = {
    request,

    // Authentication
    login,
    logout,
    saveToken,
    getToken,
    clearToken,
    getRole,
    getCurrentUser,
    requireRole,

    // Villages and animals
    getVillages,
    createAnimal,
    getAnimal,
    getAnimals,
    linkTag,
    getAnimalHistory,
    claimPdfUrl,

    // Farmer
    intake,
    confirmCase,
    getCase,
    familyConfirm,

    // Paravet
    getQueue,
    acknowledgeCase,
    visitDone,
    needsVet,
    needsTransport,

    // Notifications and reminders
    getNotifications,
    acknowledgeNotification,
    getReminders,

    // Photos
    uploadPhoto,
    getCasePhoto,

    // Union
    getUnionCases,
    getUnionAlerts,
    getUnionPayouts,
    approvePayout,
    getUnionRoi,
    getUnionBenchmarks,

    // Demo
    seedOutbreak,
    fastForward,
    resetDemo,

    // Offline
    flushOfflineQueue,
    getOfflineQueue,
};

// Retry queued requests when the browser comes online.
window.addEventListener("online", flushOfflineQueue);
