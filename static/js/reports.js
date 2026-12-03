
async function exportCSV() {

    try {

        const response = await fetch("/api/reviews");
        const result = await response.json();

        if (!response.ok || !result.success) {
            throw new Error("Unable to retrieve reviews");
        }

        if (!result.reviews.length) {
            alert("No reviews available to export.");
            return;
        }

        const headers = [
            "ID",
            "Review",
            "Sentiment",
            "Confidence",
            "Positive Score",
            "Negative Score",
            "Created At"
        ];

        const rows = result.reviews.map(review => [
            review.id,
            review.review,
            review.sentiment,
            review.confidence,
            review.positive_score,
            review.negative_score,
            review.created_at
        ]);

        const csv = [headers, ...rows]
            .map(row => row.map(value =>
                '"' + String(value ?? "").replace(/"/g, '""') + '"'
            ).join(","))
            .join("\n");

        const blob = new Blob(
            ["\uFEFF" + csv],
            { type: "text/csv;charset=utf-8;" }
        );

        const url = URL.createObjectURL(blob);
        const link = document.createElement("a");

        link.href = url;
        link.download = "customer_sentiment_report.csv";
        link.click();

        URL.revokeObjectURL(url);

    } catch (error) {
        alert(error.message);
    }
}
