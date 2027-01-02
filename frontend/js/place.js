
const API_URL = "http://127.0.0.1:8000";

const params = new URLSearchParams(window.location.search);
const placeId = params.get("id");

// -------------------------------
// LOAD PLACE DETAILS
// -------------------------------

async function loadPlaceDetails() {
    const container = document.getElementById("place-details");

    if (!placeId) {
        container.innerHTML = "<h2>No place selected.</h2>";
        return;
    }

    try {
        const response = await fetch(`${API_URL}/places/`);

        if (!response.ok) {
            throw new Error("Unable to load places");
        }

        const places = await response.json();

        const place = places.find(
            item => String(item.id) === String(placeId)
        );

        if (!place) {
            container.innerHTML = "<h2>Place not found.</h2>";
            return;
        }

        container.innerHTML = `
            <h2>${escapeHTML(place.name)}</h2>
            <p>Category: ${escapeHTML(place.category)}</p>
            <p>Address: ${escapeHTML(place.address)}</p>

            <div id="crowd-information">
                Loading crowd information...
            </div>
        `;

        await loadCrowdInformation(place.id);

    } catch (error) {
        console.error(error);
        container.innerHTML = "<h2>Unable to load place details.</h2>";
    }
}

// -------------------------------
// LOAD CROWD INFORMATION
// -------------------------------

async function loadCrowdInformation(id) {
    const crowdContainer = document.getElementById("crowd-information");

    try {
        const response = await fetch(`${API_URL}/crowd/${id}`);
        const data = await response.json();

        crowdContainer.innerHTML = `
            <h3>Crowd Information</h3>

            <p>
                Crowd Level:
                ${escapeHTML(data.crowd_level || "Unavailable")}
            </p>

            <p>
                Occupancy:
                ${
                    data.occupancy_percentage != null
                    ? data.occupancy_percentage + "%"
                    : "Unavailable"
                }
            </p>

            <p>
                Waiting People:
                ${
                    data.waiting_people != null
                    ? data.waiting_people
                    : "Not reported"
                }
            </p>

            <p>
                Last Updated:
                ${
                    data.updated_at
                    ? new Date(data.updated_at).toLocaleString()
                    : "Not available"
                }
            </p>
        `;

    } catch (error) {
        console.error(error);
        crowdContainer.textContent = "Crowd information unavailable.";
    }
}

// -------------------------------
// VISITOR LOGIN
// -------------------------------

const loginForm = document.getElementById("visitor-login-form");

loginForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const email = document.getElementById("visitor-email").value;
    const password = document.getElementById("visitor-password").value;
    const message = document.getElementById("login-message");

    message.textContent = "Logging in...";

    try {
        const response = await fetch(`${API_URL}/auth/login`, {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                email: email,
                password: password
            })
        });

        const data = await response.json();
        
        if (!response.ok) {
            const errorMessage =
             typeof data.detail === "string"
              ? data.detail
               : JSON.stringify(data.detail || data);
             
            throw new Error(errorMessage);
        }

        if (data.role !== "visitor") {
            throw new Error("Please use a visitor account.");
        }

        localStorage.setItem("crowdless_token", data.access_token);

        message.textContent = "Login successful! You can now submit crowd reports.";
        message.style.color = "green";

        loginForm.reset();

    } catch (error) {
        message.textContent = error.message;
        message.style.color = "red";
    }
});

// -------------------------------
// SUBMIT CROWD REPORT
// -------------------------------

const reportForm = document.getElementById("crowd-report-form");

reportForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const message = document.getElementById("report-message");
    const token = localStorage.getItem("crowdless_token");

    if (!token) {
        message.textContent = "Please login before submitting a report.";
        message.style.color = "red";
        return;
    }

    const crowdLevel = document.getElementById("crowd-level").value;
    const estimatedPeopleValue = document.getElementById("estimated-people").value;

    const reportData = {
        place_id: Number(placeId),
        crowd_level: crowdLevel,
        estimated_people: estimatedPeopleValue === ""
            ? null
            : Number(estimatedPeopleValue)
    };

    message.textContent = "Submitting your report...";

    try {
        const response = await fetch(`${API_URL}/reports/`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json",
                "Authorization": `Bearer ${token}`
            },

            body: JSON.stringify(reportData)
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Unable to submit report");
        }

        message.textContent =
            "Report submitted successfully! It is now pending admin approval.";

        message.style.color = "green";

        reportForm.reset();

    } catch (error) {
        message.textContent = error.message;
        message.style.color = "red";
    }
});

// -------------------------------
// SECURITY: ESCAPE HTML
// -------------------------------

function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[char]);
}

// Start the page
loadPlaceDetails();
