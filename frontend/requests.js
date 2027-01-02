const statusLine = document.querySelector("#status");
const requestsList = document.querySelector("#requests-list");
const refreshBtn = document.querySelector("#refresh-btn");

async function loadRequests() {
  if (!token) {
    statusLine.textContent = "You are not signed in. Go to Stall Map to sign in first.";
    requestsList.replaceChildren();
    return;
  }

  statusLine.textContent = "Loading your requests...";
  try {
    const items = await api("reservations/");
    requestsList.replaceChildren();

    if (!items.length) {
      statusLine.textContent = "You have not submitted any stall requests yet.";
      return;
    }

    for (const req of items) {
      const li = document.createElement("li");
      li.className = "stall-btn";
      if (req.status === "approved") li.classList.add("selected");
      if (req.status === "declined") li.classList.add("reserved");

      const stallLabel = req.stall_code || (req.stall && req.stall.code) || `Stall #${req.stall}`;
      li.innerHTML = `
        <strong>${stallLabel}</strong>
        <span>Request ID: #${req.id}</span>
        <span class="badge">Decision: ${req.status}</span>
      `;
      requestsList.append(li);
    }

    statusLine.textContent = `Showing ${items.length} request(s).`;
  } catch (err) {
    statusLine.textContent = `Could not load requests: ${err.message}`;
  }
}

refreshBtn.addEventListener("click", loadRequests);
loadRequests();