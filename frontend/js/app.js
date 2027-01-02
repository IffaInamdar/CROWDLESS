
// ===================================
// CROWDLESS - Frontend Application
// ===================================

const API_URL = "http://127.0.0.1:8000";

let allPlaces = [];

// ===================================
// 1. Get HTML Elements
// ===================================

const searchInput = document.querySelector(".search-box input");
const searchButton = document.querySelector(".search-box button");
const discoverSection = document.querySelector(".discover");
const categoryCards = document.querySelectorAll(".category-card");

// Create places container
const placesContainer = document.createElement("div");
placesContainer.className = "place-grid";

const emptyState = discoverSection.querySelector(".empty-state");

if (emptyState) {
    emptyState.replaceWith(placesContainer);
}


// ===================================
// 2. Fetch Places from Backend
// ===================================

async function loadPlaces() {

    placesContainer.innerHTML = "<p>Loading places...</p>";

    try {

        const response = await fetch(`${API_URL}/places/`);

        if (!response.ok) {
            throw new Error("Unable to fetch places");
        }

        allPlaces = await response.json();

        displayPlaces(allPlaces);

    } catch (error) {

        console.error("Places loading error:", error);

        placesContainer.innerHTML = `
            <p>Unable to connect to CROWDLESS.
            Please check whether the backend is running.</p>
        `;
    }
}


// ===================================
// 3. Display Place Cards
// ===================================

function displayPlaces(places) {

    placesContainer.innerHTML = "";

    if (places.length === 0) {

        placesContainer.innerHTML = `
            <p>No places found. Add places to our database first.</p>
        `;

        return;
    }

    for (const place of places) {

        const card = document.createElement("div");
        card.className = "place-card";

        card.innerHTML = `
            <h3>${escapeHTML(place.name)}</h3>

            <p>${escapeHTML(place.category)}</p>

            <p>${escapeHTML(place.address)}</p>

            <p class="crowd-status">
                Checking crowd status...
            </p>

            <a
                href="place.html?id=${encodeURIComponent(place.id)}"
                class="view-details-btn"
            >
                View Details →
            </a>
        `;

        placesContainer.appendChild(card);

        loadCrowdStatus(place.id, card);
    }
}


// ===================================
// 4. Fetch Crowd Status
// ===================================

async function loadCrowdStatus(placeId, card) {

    const statusElement = card.querySelector(".crowd-status");

    try {

        const response = await fetch(
            `${API_URL}/crowd/${placeId}`
        );

        if (!response.ok) {
            throw new Error("Crowd status unavailable");
        }

        const data = await response.json();

        const level = data.crowd_level || "Unavailable";

        statusElement.textContent = "Crowd Level: " + level;

        statusElement.className = "crowd-status";

        if (level === "Low") {
            statusElement.classList.add("crowd-low");
        }
        else if (level === "Moderate") {
            statusElement.classList.add("crowd-moderate");
        }
        else if (level === "High") {
            statusElement.classList.add("crowd-high");
        }
        else if (level === "Very High") {
            statusElement.classList.add("crowd-very-high");
        }
        else {
            statusElement.classList.add("crowd-unavailable");
        }

        // Display occupancy percentage
        if (data.occupancy_percentage !== undefined &&
            data.occupancy_percentage !== null) {

            const occupancyInfo = document.createElement("p");

            occupancyInfo.textContent =
                "Occupancy: " + data.occupancy_percentage + "%";

            occupancyInfo.className = "occupancy-info";

            card.appendChild(occupancyInfo);
        }

        // Display last updated time
        if (data.updated_at) {

            const updatedInfo = document.createElement("p");

            const updatedTime = new Date(data.updated_at);

            updatedInfo.textContent =
                "Last updated: " + updatedTime.toLocaleString();

            updatedInfo.className = "updated-info";

            card.appendChild(updatedInfo);
        }

    } catch (error) {

        console.error("Crowd status error:", error);

        statusElement.textContent = "Crowd Level: Unavailable";
        statusElement.className = "crowd-status crowd-unavailable";
    }
}


// ===================================
// 5. Search Places
// ===================================

function searchPlaces() {

    const searchText = searchInput.value
        .trim()
        .toLowerCase();

    const filteredPlaces = allPlaces.filter(place => {

        return (
            place.name.toLowerCase().includes(searchText) ||
            place.category.toLowerCase().includes(searchText) ||
            place.address.toLowerCase().includes(searchText)
        );

    });

    displayPlaces(filteredPlaces);

}

searchButton.addEventListener("click", searchPlaces);

searchInput.addEventListener("keydown", function(event) {

    if (event.key === "Enter") {
        searchPlaces();
    }

});


// ===================================
// 6. Category Filters
// ===================================

categoryCards.forEach(card => {

    card.style.cursor = "pointer";

    card.addEventListener("click", function() {

        const category = card.querySelector("h3")
            .textContent.trim().toLowerCase();

        const categoryMap = {

            "restaurants": ["restaurant", "restaurants"],

            "cafés": ["cafe", "cafes", "café"],

            "cafes": ["cafe", "cafes", "café"],

            "salons": ["salon"],

            "gyms": ["gym"],

            "malls": ["mall"],

            "government offices": [
                "government office",
                "government offices"
            ]

        };

        const matchingCategories =
            categoryMap[category] || [category];

        const filteredPlaces = allPlaces.filter(place => {

            return matchingCategories.includes(
                place.category.trim().toLowerCase()
            );

        });

        displayPlaces(filteredPlaces);

        discoverSection.scrollIntoView({
            behavior: "smooth"
        });

    });

});


// ===================================
// 7. Prevent HTML Injection
// ===================================

function escapeHTML(value) {

    return String(value).replace(/[&<>"']/g, character => {

        const entities = {
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;"
        };

        return entities[character];

    });

}


// ===================================
// 8. Load Places on Page Start
// ===================================

loadPlaces();


// ===================================
// 9. CROWDLESS Interactive Map
// ===================================

// Create map centered on Pune

const crowdlessMap = L.map("crowdless-map").setView(
    [18.5204, 73.8567],
    12
);

// Load OpenStreetMap tiles

L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {

    attribution: "&copy; OpenStreetMap contributors"

}).addTo(crowdlessMap);


// Create separate marker group

const placeMarkerGroup = L.layerGroup().addTo(crowdlessMap);


// ===================================
// 10. Load Places on Map
// ===================================

async function loadPlacesOnMap() {

    try {

        const response = await fetch(`${API_URL}/places/`);

        if (!response.ok) {
            throw new Error("Unable to load map places");
        }

        const places = await response.json();

        // Clear only place markers

        placeMarkerGroup.clearLayers();

        for (const place of places) {

            if (
                place.latitude == null ||
                place.longitude == null
            ) {
                continue;
            }

            let crowdLevel = "Unavailable";

            try {

                const crowdResponse = await fetch(
                    `${API_URL}/crowd/${place.id}`
                );

                if (!crowdResponse.ok) {
                    throw new Error("Crowd information unavailable");
                }

                const crowdData = await crowdResponse.json();

                crowdLevel = crowdData.crowd_level || "Unavailable";

            } catch (error) {

                console.error("Map crowd status error:", error);

            }


            // Set marker colours

            let markerColor = "#64748b";

            if (crowdLevel === "Low") {
                markerColor = "#22c55e";
            }
            else if (crowdLevel === "Moderate") {
                markerColor = "#eab308";
            }
            else if (crowdLevel === "High") {
                markerColor = "#f97316";
            }
            else if (crowdLevel === "Very High") {
                markerColor = "#ef4444";
            }


            // Create marker icon

            const markerIcon = L.divIcon({

                className: "custom-map-marker",

                html: `
                    <div style="
                        background-color: ${markerColor};
                        width: 18px;
                        height: 18px;
                        border-radius: 50%;
                        border: 3px solid white;
                        box-shadow: 0 2px 6px rgba(0,0,0,0.4);
                    "></div>
                `,

                iconSize: [24, 24],

                iconAnchor: [12, 12]

            });


            // Add marker

            const marker = L.marker(

                [place.latitude, place.longitude],

                { icon: markerIcon }

            ).addTo(placeMarkerGroup);


            // Add popup

            marker.bindPopup(`

                <b>${escapeHTML(place.name)}</b><br>

                ${escapeHTML(place.category)}<br>

                Crowd Level: ${escapeHTML(crowdLevel)}<br>

                <a href="place.html?id=${encodeURIComponent(place.id)}">
                    View Details
                </a>

            `);

        }

    } catch (error) {

        console.error("Map loading error:", error);

    }

}


// Initial map loading

loadPlacesOnMap();


// ===================================
// 11. CROWDLESS Map Legend
// ===================================

const legend = L.control({
    position: "bottomright"
});

legend.onAdd = function() {

    const div = L.DomUtil.create("div", "map-legend");

    div.innerHTML = `

        <h4>Crowd Levels</h4>

        <p>🟢 Low</p>

        <p>🟡 Moderate</p>

        <p>🟠 High</p>

        <p>🔴 Very High</p>

        <p>⚪ Unavailable</p>

    `;

    return div;

};

legend.addTo(crowdlessMap);


// ===================================
// 12. Automatically Refresh Map
// ===================================

setInterval(() => {

    loadPlacesOnMap();

}, 60000);
