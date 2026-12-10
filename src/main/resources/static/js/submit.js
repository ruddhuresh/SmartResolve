const form = document.getElementById("complaint-form");
const messageBox = document.getElementById("message");
const submitButton = document.getElementById("submit-button");

function showMessage(type, lines) {
    messageBox.className = "message " + type;
    messageBox.replaceChildren();
    lines.forEach(function (line) {
        const paragraph = document.createElement("p");
        paragraph.textContent = line;
        messageBox.appendChild(paragraph);
    });
}

form.addEventListener("submit", async function (event) {
    event.preventDefault();

    const payload = {
        customerName: document.getElementById("customerName").value,
        customerEmail: document.getElementById("customerEmail").value,
        complaintText: document.getElementById("complaintText").value
    };

    submitButton.disabled = true;
    submitButton.textContent = "Submitting...";

    try {
        const response = await fetch("/api/complaints", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });

        if (response.status === 201) {
            const saved = await response.json();
            showMessage("success", [
                "Your complaint has been submitted.",
                "Reference number: #" + saved.id,
                "Status: " + saved.status
            ]);
            form.reset();
        } else if (response.status === 400) {
            const error = await response.json();
            const lines = error.errors ? Object.values(error.errors) : [error.message];
            showMessage("error", lines);
        } else {
            showMessage("error", ["Something went wrong on our side. Please try again later."]);
        }
    } catch (networkError) {
        showMessage("error", ["Could not reach the server. Please check your connection and try again."]);
    } finally {
        submitButton.disabled = false;
        submitButton.textContent = "Submit complaint";
    }
});