const STATUS_LABELS = {
    OPEN: "Open",
    IN_PROGRESS: "In Progress",
    RESOLVED: "Resolved"
};

const tableBody = document.getElementById("complaints-body");
const summary = document.getElementById("summary");
const messageBox = document.getElementById("message");
const statusFilter = document.getElementById("status-filter");
const refreshButton = document.getElementById("refresh-button");
const dialog = document.getElementById("details-dialog");

let allComplaints = [];

function showMessage(type, text) {
    messageBox.className = "message " + type;
    messageBox.textContent = text;
}

function clearMessage() {
    messageBox.className = "message hidden";
    messageBox.textContent = "";
}

function formatDate(value) {
    return value ? value.replace("T", " ").substring(0, 16) : "";
}

function truncate(text, maxLength) {
    return text.length > maxLength ? text.substring(0, maxLength) + "..." : text;
}

function makeCell(text) {
    const cell = document.createElement("td");
    cell.textContent = text;
    return cell;
}

function makeCategoryBadge(category) {
    const badge = document.createElement("span");
    if (category) {
        badge.className = "badge badge-category";
        badge.textContent = category;
    } else {
        badge.className = "badge badge-review";
        badge.textContent = "Needs review";
    }
    return badge;
}

async function readErrorMessage(response, fallback) {
    try {
        const body = await response.json();
        if (body.errors) {
            return Object.values(body.errors).join(" ");
        }
        return body.message || fallback;
    } catch (parseError) {
        return fallback;
    }
}

async function loadComplaints() {
    try {
        const response = await fetch("/api/complaints");
        if (!response.ok) {
            showMessage("error", "Could not load complaints. Please try again.");
            return;
        }
        allComplaints = await response.json();
        clearMessage();
        renderTable();
    } catch (networkError) {
        showMessage("error", "Could not reach the server. Please check that it is running.");
    }
}

async function updateStatus(complaint, select) {
    const newStatus = select.value;
    const previousStatus = complaint.status;
    select.disabled = true;

    try {
        const response = await fetch("/api/complaints/" + complaint.id + "/status", {
            method: "PUT",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ status: newStatus })
        });

        if (response.ok) {
            complaint.status = newStatus;
            clearMessage();
            renderTable();
        } else {
            select.value = previousStatus;
            showMessage("error", await readErrorMessage(response, "Could not update the status."));
        }
    } catch (networkError) {
        select.value = previousStatus;
        showMessage("error", "Could not reach the server. The status was not changed.");
    } finally {
        select.disabled = false;
    }
}

async function deleteComplaint(complaint) {
    const confirmed = window.confirm("Delete complaint #" + complaint.id + "? This cannot be undone.");
    if (!confirmed) {
        return;
    }

    try {
        const response = await fetch("/api/complaints/" + complaint.id, { method: "DELETE" });

        if (response.status === 204) {
            allComplaints = allComplaints.filter(function (item) {
                return item.id !== complaint.id;
            });
            clearMessage();
            renderTable();
        } else if (response.status === 404) {
            showMessage("error", "That complaint no longer exists. The list has been refreshed.");
            loadComplaints();
        } else {
            showMessage("error", "Could not delete the complaint.");
        }
    } catch (networkError) {
        showMessage("error", "Could not reach the server. Nothing was deleted.");
    }
}

function showDetails(complaint) {
    document.getElementById("detail-title").textContent = "Complaint #" + complaint.id;
    document.getElementById("detail-name").textContent = complaint.customerName;
    document.getElementById("detail-email").textContent = complaint.customerEmail;
    document.getElementById("detail-created").textContent = formatDate(complaint.createdAt);
    document.getElementById("detail-status").textContent = STATUS_LABELS[complaint.status] || complaint.status;
    document.getElementById("detail-category").textContent =
        complaint.predictedCategory || "Needs review (no prediction)";
    document.getElementById("detail-text").textContent = complaint.complaintText;
    dialog.showModal();
}

function makeStatusSelect(complaint) {
    const select = document.createElement("select");
    Object.keys(STATUS_LABELS).forEach(function (value) {
        const option = document.createElement("option");
        option.value = value;
        option.textContent = STATUS_LABELS[value];
        option.selected = value === complaint.status;
        select.appendChild(option);
    });
    select.addEventListener("change", function () {
        updateStatus(complaint, select);
    });
    return select;
}

function makeCustomerCell(complaint) {
    const cell = document.createElement("td");
    const name = document.createElement("div");
    name.textContent = complaint.customerName;
    const email = document.createElement("div");
    email.className = "cell-sub";
    email.textContent = complaint.customerEmail;
    cell.appendChild(name);
    cell.appendChild(email);
    return cell;
}

function makeActionsCell(complaint) {
    const cell = document.createElement("td");

    const viewButton = document.createElement("button");
    viewButton.type = "button";
    viewButton.className = "btn-small";
    viewButton.textContent = "View";
    viewButton.addEventListener("click", function () {
        showDetails(complaint);
    });

    const deleteButton = document.createElement("button");
    deleteButton.type = "button";
    deleteButton.className = "btn-small btn-danger";
    deleteButton.textContent = "Delete";
    deleteButton.addEventListener("click", function () {
        deleteComplaint(complaint);
    });

    cell.appendChild(viewButton);
    cell.appendChild(deleteButton);
    return cell;
}

function renderTable() {
    const filter = statusFilter.value;
    const visible = allComplaints.filter(function (complaint) {
        return filter === "ALL" || complaint.status === filter;
    });

    tableBody.replaceChildren();

    if (visible.length === 0) {
        const row = document.createElement("tr");
        const cell = makeCell("No complaints to show.");
        cell.colSpan = 7;
        row.appendChild(cell);
        tableBody.appendChild(row);
    }

    visible.forEach(function (complaint) {
        const row = document.createElement("tr");

        row.appendChild(makeCell("#" + complaint.id));
        row.appendChild(makeCustomerCell(complaint));

        const textCell = makeCell(truncate(complaint.complaintText, 80));
        textCell.title = complaint.complaintText;
        row.appendChild(textCell);

        const categoryCell = document.createElement("td");
        categoryCell.appendChild(makeCategoryBadge(complaint.predictedCategory));
        row.appendChild(categoryCell);

        const statusCell = document.createElement("td");
        statusCell.appendChild(makeStatusSelect(complaint));
        row.appendChild(statusCell);

        row.appendChild(makeCell(formatDate(complaint.createdAt)));
        row.appendChild(makeActionsCell(complaint));

        tableBody.appendChild(row);
    });

    summary.textContent = "Showing " + visible.length + " of " + allComplaints.length + " complaints";
}

statusFilter.addEventListener("change", renderTable);
refreshButton.addEventListener("click", loadComplaints);
document.getElementById("close-dialog").addEventListener("click", function () {
    dialog.close();
});

loadComplaints();
