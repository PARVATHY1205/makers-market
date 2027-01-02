let token = sessionStorage.getItem("authToken") || "";

function setToken(newToken) {
  token = newToken;
  if (newToken) {
    sessionStorage.setItem("authToken", newToken);
  } else {
    sessionStorage.removeItem("authToken");
  }
}

async function api(path, method = "GET", body) {
  const headers = { Accept: "application/json" };
  if (token) headers.Authorization = "Token " + token;
  if (body !== undefined) headers["Content-Type"] = "application/json";

  const response = await fetch("/api/" + path, {
    method,
    headers,
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });

  const data = response.status === 204 ? null : await response.json();
  if (!response.ok) {
    throw new Error(data?.detail || JSON.stringify(data));
  }
  return data;
}
