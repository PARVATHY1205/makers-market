const loginForm = document.querySelector("#login-form");
const signedInBar = document.querySelector("#signed-in-bar");
const logoutBtn = document.querySelector("#logout-btn");
const authStatus = document.querySelector("#auth-status");

const zoneFilter = document.querySelector("#zone-filter");
const stallGrid = document.querySelector("#stall-grid");
const statusLine = document.querySelector("#status");

const selectionDetails = document.querySelector("#selection-details");
const reserveForm = document.querySelector("#reserve-form");
const reserveBtn = document.querySelector("#reserve-btn");
const reserveStatus = document.querySelector("#reserve-status");

let stalls = [];
let selectedStallId = null;

function updateAuthUI() {
  if (token) {
    loginForm.hidden = true;
    signedInBar.hidden = false;
  } else {
    loginForm.hidden = false;
    signedInBar.hidden = true;
  }
}

function populateZones() {
  const current = zoneFilter.value;
  const zones = [...new Set(stalls.map((s) => s.zone))];
  zoneFilter.replaceChildren();

  const allOpt = document.createElement("option");
  allOpt.value = "";
  allOpt.textContent = "All Zones";
  zoneFilter.append(allOpt);

  for (const z of zones) {
    const opt = document.createElement("option");
    opt.value = z;
    opt.textContent = z;
    zoneFilter.append(opt);
  }
  zoneFilter.value = current;
}

function updateSelectionPanel() {
  const chosen = stalls.find((s) => s.id === selectedStallId);
  if (!chosen) {
    selectionDetails.textContent = "Click any stall button above to inspect its zone, size, and availability.";
    reserveBtn.disabled = true;
    return;
  }

  if (chosen.status === "reserved") {
    selectionDetails.textContent = `Stall ${chosen.code} (${chosen.zone}, ${chosen.size}) is already RESERVED and cannot be requested.`;
    reserveBtn.disabled = true;
  } else {
    selectionDetails.textContent = `Selected: Stall ${chosen.code} — Zone: ${chosen.zone}, Size: ${chosen.size} (Status: ${chosen.status}).`;
    reserveBtn.disabled = !token;
  }
}

function render() {
  const chosenZone = zoneFilter.value;
  const visible = chosenZone
    ? stalls.filter((s) => s.zone === chosenZone)
    : stalls;

  // Clear selection if filter hides the selected stall
  if (selectedStallId && !visible.some((s) => s.id === selectedStallId)) {
    selectedStallId = null;
  }

  stallGrid.replaceChildren();

  for (const stall of visible) {
    const li = document.createElement("li");
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "stall-btn";
    if (stall.id === selectedStallId) btn.classList.add("selected");
    if (stall.status === "reserved") btn.classList.add("reserved");

    btn.innerHTML = `
      <strong>${stall.code}</strong>
      <span>${stall.zone} (${stall.size})</span>
      <span class="badge">Status: ${stall.status}</span>
    `;

    btn.addEventListener("click", () => {
      selectedStallId = stall.id;
      reserveStatus.textContent = "";
      render();
    });

    li.append(btn);
    stallGrid.append(li);
  }

  statusLine.textContent = visible.length
    ? `Showing ${visible.length} of ${stalls.length} stalls.`
    : "No stalls match this zone.";

  updateSelectionPanel();
}

async function loadStalls() {
  statusLine.textContent = "Loading stalls...";
  try {
    stalls = await api("stalls/");
    populateZones();
    render();
  } catch (err) {
    statusLine.textContent = token
      ? `Could not load stalls: ${err.message}`
      : "Please sign in above to view and reserve stalls.";
  }
}

loginForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  authStatus.textContent = "Signing in...";
  const username = document.querySelector("#username").value.trim();
  const password = document.querySelector("#password").value;

  try {
    const data = await api("login/", "POST", { username, password });
    setToken(data.token);
    authStatus.textContent = `Signed in as ${username}.`;
    updateAuthUI();
    await loadStalls();
  } catch (err) {
    authStatus.textContent = `Sign-in failed: ${err.message}`;
  }
});

logoutBtn.addEventListener("click", () => {
  setToken("");
  stalls = [];
  selectedStallId = null;
  stallGrid.replaceChildren();
  authStatus.textContent = "Signed out.";
  statusLine.textContent = "";
  updateAuthUI();
  updateSelectionPanel();
});

zoneFilter.addEventListener("change", render);

reserveForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  if (!selectedStallId) return;

  reserveBtn.disabled = true;
  reserveStatus.textContent = "Submitting request...";
  try {
    await api("reservations/", "POST", { stall_id: selectedStallId });
    reserveStatus.textContent = "Reservation request submitted! Status: pending.";
    await loadStalls();
  } catch (err) {
    reserveStatus.textContent = `Request failed: ${err.message}`;
  } finally {
    updateSelectionPanel();
  }
});

updateAuthUI();
loadStalls();