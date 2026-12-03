
let sentimentChart = null;
let overviewChart = null;

async function loadDashboard() {
    try {
        const response = await fetch("/api/dashboard");
        const result = await response.json();

        if (!response.ok || !result.success) {
            throw new Error("Dashboard API failed");
        }

        const data = result.data;

        document.getElementById("totalReviews").textContent =
            data.total_reviews;

        document.getElementById("positiveReviews").textContent =
            data.positive;

        document.getElementById("negativeReviews").textContent =
            data.negative;

        document.getElementById("averageConfidence").textContent =
            data.average_confidence + "%";

        document.getElementById("recentReviews").innerHTML =
            data.recent_reviews.length
            ? data.recent_reviews.map(review => `
                <tr>
                    <td>#${review.id}</td>
                    <td class="review-cell">
                        ${escapeHTML(review.review)}
                    </td>
                    <td>
                        <span class="badge ${review.sentiment.toLowerCase()}">
                            ${escapeHTML(review.sentiment)}
                        </span>
                    </td>
                    <td>${review.confidence}%</td>
                    <td>${escapeHTML(review.created_at)}</td>
                </tr>
            `).join("")
            : `<tr><td colspan="5" class="empty">
                No reviews analyzed yet.
               </td></tr>`;

        createCharts(data);

    } catch (error) {
        console.error(error);

        document.getElementById("recentReviews").innerHTML =
            `<tr><td colspan="5" class="empty">
            Unable to load dashboard. Check Flask server.
            </td></tr>`;
    }
}

function createCharts(data) {

    if (sentimentChart) sentimentChart.destroy();
    if (overviewChart) overviewChart.destroy();

    sentimentChart = new Chart(
        document.getElementById("sentimentChart"),
        {
            type: "doughnut",
            data: {
                labels: ["Positive", "Negative", "Neutral"],
                datasets: [{
                    data: [
                        data.positive,
                        data.negative,
                        data.neutral
                    ],
                    backgroundColor: [
                        "#34d399",
                        "#fb7185",
                        "#fbbf24"
                    ],
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: "bottom",
                        labels: { color: "#cbd5e1" }
                    }
                }
            }
        }
    );

    overviewChart = new Chart(
        document.getElementById("overviewChart"),
        {
            type: "bar",
            data: {
                labels: ["Positive", "Negative", "Neutral"],
                datasets: [{
                    label: "Reviews",
                    data: [
                        data.positive,
                        data.negative,
                        data.neutral
                    ],
                    backgroundColor: [
                        "#34d399",
                        "#fb7185",
                        "#fbbf24"
                    ],
                    borderRadius: 7
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    x: {
                        ticks: { color: "#cbd5e1" },
                        grid: { display: false }
                    },
                    y: {
                        beginAtZero: true,
                        ticks: { color: "#cbd5e1", precision: 0 },
                        grid: { color: "#26344c" }
                    }
                },
                plugins: {
                    legend: { display: false }
                }
            }
        }
    );
}

function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[character]);
}

document.addEventListener("DOMContentLoaded", loadDashboard);
