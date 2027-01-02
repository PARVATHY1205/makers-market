const statusLine = document.querySelector("#status");
const staffList = document.querySelector("#staff-list");
const statusFilter = document.querySelector("#status-filter");
const refreshBtn = document.querySelector("#refresh-btn");

let allRequests = [];

async function decideRequest(id, decision) {
  statusLine.textContent = `Submitting ${decision} for request #${id}...`;
  try {
    await api(`reservations/${id}/decide/`, "POST", { status: decision });
    statusLine.textContent = `Request #${id} marked as ${decision}.`;
    await loadQueue();
  } catch (err) {
    statusLine.textContent = `Action failed: ${err.message}`;
  }
}

function renderQueue() {
  const chosenStatus = statusFilter.value;
  const visible = chosenStatus
    ? allRequests.filter((r) => r.status === chosenStatus)
    : allRequests;

  staffList.replaceChildren();

  for (const req of visible) {
    const li = document.createElement("li");
    li.className = "stall-btn";
    if (req.status === "approved") li.classList.add("selected");
    if (req.status === "declined") li.classList.add("reserved");

    const stallLabel = req.stall_code || (req.stall && req.stall.code) || `Stall #${req.stall}`;
    const vendorLabel = req.vendor_username || req.vendor || "Vendor";

    const info = document.createElement("div");
    info.innerHTML = `
      <strong>${stallLabel}</strong><br>
      <span>Vendor: ${vendorLabel}</span><br>
      <span class="badge">Status: ${req.status}</span>
    `;
    li.append(info);

    if (req.status === "pending") {
      const actions = document.createElement("div");
      actions.className = "controls";
      actions.style.marginTop = "0.75rem";
      actions.style.marginBottom = "0";

      const approveBtn = document.createElement("button");
      approveBtn.type = "button";
      approveBtn.textContent = "Approve";
      approveBtn.addEventListener("click", () => decideRequest(req.id, "approved"));

      const declineBtn = document.createElement("button");
      declineBtn.type = "button";
      declineBtn.textContent = "Decline";
      declineBtn.addEventListener("click", () => decideRequest(req.id, "declined"));

      actions.append(approveBtn, declineBtn);
      li.append(actions);
    }

    staffList.append(li);
  }

  statusLine.textContent = visible.length
    ? `Showing ${visible.length} request(s).`
    : "No requests match this filter.";
}

async function loadQueue() {
  if (!token) {
    statusLine.textContent = "Sign in with a staff account on Stall Map first.";
    staffList.replaceChildren();
    return;
  }

  statusLine.textContent = "Loading staff queue...";
  try {
    allRequests = await api("reservations/");
    renderQueue();
  } catch (err) {
    statusLine.textContent = `Could not load queue: ${err.message}`;
  }
}

statusFilter.addEventListener("change", renderQueue);
refreshBtn.addEventListener("click", loadQueue);
loadQueue();