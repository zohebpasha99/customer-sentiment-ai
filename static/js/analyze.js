
const analyzeForm = document.getElementById("analyzeForm");

analyzeForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const review = document.getElementById("reviewInput").value.trim();
    const button = document.getElementById("analyzeButton");
    const message = document.getElementById("analysisMessage");
    const resultBox = document.getElementById("resultBox");

    if (!review) {
        showMessage("Please enter a customer review.", "error");
        return;
    }

    button.disabled = true;
    button.textContent = "Analyzing...";

    resultBox.classList.remove("show");
    message.className = "message";

    try {

        const response = await fetch("/api/analyze", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ review })
        });

        const result = await response.json();

        if (!response.ok || !result.success) {
            throw new Error(result.error || "Analysis failed");
        }

        const prediction = result.result;

        const sentimentElement =
            document.getElementById("sentimentResult");

        sentimentElement.textContent = prediction.sentiment;
        sentimentElement.className =
            "result-value " + prediction.sentiment.toLowerCase();

        document.getElementById("confidenceResult").textContent =
            prediction.confidence + "%";

        document.getElementById("confidenceBar").style.width =
            prediction.confidence + "%";

        document.getElementById("positiveScore").textContent =
            prediction.positive_score + "%";

        document.getElementById("negativeScore").textContent =
            prediction.negative_score + "%";

        resultBox.classList.add("show");

        showMessage("Review analyzed and saved successfully!", "success");

    } catch (error) {

        showMessage(error.message, "error");

    } finally {

        button.disabled = false;
        button.innerHTML =
            '<i class="bi bi-stars"></i> Analyze Sentiment';

    }
});

function showMessage(text, type) {

    const message = document.getElementById("analysisMessage");

    message.textContent = text;
    message.className = "message " + type;
}
