
let allReviews = [];

async function loadHistory() {

    const table = document.getElementById("historyTable");

    try {

        const response = await fetch("/api/reviews");
        const result = await response.json();

        if (!response.ok || !result.success) {
            throw new Error("Unable to load history");
        }

        allReviews = result.reviews;
        displayReviews(allReviews);

    } catch (error) {

        table.innerHTML =
            '<tr><td colspan="6">Unable to load reviews.</td></tr>';

        console.error(error);
    }
}

function displayReviews(reviews) {

    const table = document.getElementById("historyTable");

    if (!reviews.length) {
        table.innerHTML =
            '<tr><td colspan="6" class="empty">No reviews found.</td></tr>';
        return;
    }

    table.innerHTML = reviews.map(review => `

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

            <td>
                <button class="btn btn-danger"
                    onclick="deleteReview(${review.id})">
                    Delete
                </button>
            </td>
        </tr>

    `).join("");
}

async function deleteReview(id) {

    if (!confirm("Are you sure you want to delete this review?")) {
        return;
    }

    try {

        const response = await fetch(`/api/reviews/${id}`, {
            method: "DELETE"
        });

        const result = await response.json();

        if (!response.ok || !result.success) {
            throw new Error(result.error || "Delete failed");
        }

        await loadHistory();

    } catch (error) {
        alert(error.message);
    }
}

document.getElementById("searchInput")
    .addEventListener("input", function() {

        const search = this.value.toLowerCase();

        displayReviews(
            allReviews.filter(review =>
                review.review.toLowerCase().includes(search) ||
                review.sentiment.toLowerCase().includes(search)
            )
        );
    });

function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, c => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[c]);
}

document.addEventListener("DOMContentLoaded", loadHistory);
