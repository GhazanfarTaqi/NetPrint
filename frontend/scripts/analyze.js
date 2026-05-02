
document.getElementById("capBtn").addEventListener("click", (e) => {
  e.preventDefault();
  startCap();
});

// CURSOR
const cd = document.getElementById("cd"),
  cr = document.getElementById("cr"),
  cr2 = document.getElementById("cr2");
let mx = 0, my = 0, rx = 0, ry = 0, rx2 = 0, ry2 = 0;
document.addEventListener("mousemove", (e) => {
  mx = e.clientX; my = e.clientY;
  cd.style.left = mx + "px"; cd.style.top = my + "px";
});
(function loop() {
  rx += (mx - rx) * 0.13; ry += (my - ry) * 0.13;
  rx2 += (mx - rx2) * 0.06; ry2 += (my - ry2) * 0.06;
  cr.style.left = rx + "px"; cr.style.top = ry + "px";
  cr2.style.left = rx2 + "px"; cr2.style.top = ry2 + "px";
  requestAnimationFrame(loop);
})();

let dur = 10;

window.onload = () => {
  const s = sessionStorage.getItem("analyzeUrl");
  if (s) {
    document.getElementById("urlInput").value = s;
    sessionStorage.removeItem("analyzeUrl");
  }
};

function setDur(d, btn) {
  dur = d;
  document.querySelectorAll(".dur-btn").forEach((b) => b.classList.remove("dur-sel"));
  btn.classList.add("dur-sel");
}

function log(msg, type = "") {
  const t = document.getElementById("term");
  t.classList.add("on");
  const l = document.createElement("div");
  l.className = "tline " + (type || "");
  l.innerHTML = `<span class="pfx">›</span> ${msg}`;
  t.appendChild(l);
  t.scrollTop = t.scrollHeight;
}

function fmt(b) {
  if (b > 1048576) return (b / 1048576).toFixed(1) + "MB";
  if (b > 1024) return (b / 1024).toFixed(1) + "KB";
  return b + "B";
}

async function startCap() {
  const url = document.getElementById("urlInput").value.trim();
  if (!url) { log("ERROR: No target URL provided", "err"); return; }

  const btn = document.getElementById("capBtn");
  btn.disabled = true;
  btn.textContent = "◼ CAPTURING...";

  // Reset UI
  document.getElementById("term").innerHTML = "";
  document.getElementById("stats").classList.remove("on");
  document.getElementById("acts").classList.remove("on");
  document.getElementById("prog").classList.add("on");
  document.getElementById("progFill").style.width = "0%";
  document.getElementById("progLbl").textContent = "CAPTURING...";

  // Log initial messages
  log("TARGET: " + url);
  log("DURATION: " + dur + " SECONDS");
  log("SENDING REQUEST TO FLASK...");

  // Animate progress bar independently while fetch runs
  let el = 0;
  const capIv = setInterval(() => {
    el++;
    // Cap at 90% — last 10% fills when response arrives
    const pct = Math.min(Math.round((el / dur) * 90), 90);
    document.getElementById("progFill").style.width = pct + "%";
    document.getElementById("progPct").textContent = pct + "%";
    if (el === 1) log("INTERFACE DETECTED");
    if (el === 2) log("TRAFFIC THREAD STARTED");
    if (el === 3) log("SNIFFER ACTIVE");
  }, 1000);

 try {
    console.log("Sending request to Flask...");

    const response = await fetch("http://127.0.0.1:5000/api/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url, duration: dur }),
    });

    clearInterval(capIv);

    if (!response.ok) {
        throw new Error(`Server error: ${response.status}`);
    }

    const data = await response.json();
    console.log("Server response:", data);

    // ✅ Save to sessionStorage then redirect
    sessionStorage.setItem("fpData", JSON.stringify(data));
    console.log("About to redirect, data:", data);
    const a = document.createElement("a");
    a.href = "results.html";
    document.body.appendChild(a);
    a.click()

} catch (err) {
    clearInterval(capIv);
    console.error("Fetch error:", err);
    log("ERROR: " + err.message, "err");
    btn.disabled = false;
    btn.textContent = "▶ INITIATE CAPTURE SEQUENCE";
}
}

function demo(url) {
  return {
    site_url: url,
    total_packets: 117,
    total_bytes: 84523,
    top_protocol: "HTTPS",
    unique_ips: ["142.250.202.106", "8.8.8.8", "142.251.153.119"],
    dns_queries: ["www.google.com", "fonts.googleapis.com"],
    mean_packet_size: 722.4,
    max_packet_size: 1514,
    min_packet_size: 54,
    protocol_distribution: { TCP: 12.3, UDP: 8.5, DNS: 10.2, ICMP: 0, ARP: 2.1, HTTPS: 64.9, HTTP: 2.0 },
    behavior_label: "API-Heavy",
    confidence: 75.0,
    capture_timestamp: new Date().toISOString(),
  };
}

function done(d) {
  // Complete the progress bar
  document.getElementById("progFill").style.width = "100%";
  document.getElementById("progPct").textContent = "100%";
  document.getElementById("progLbl").textContent = "COMPLETE";

  log("CAPTURE COMPLETE", "ok");
  log("PACKETS: " + d.total_packets, "ok");
  log("BEHAVIOR: " + d.behavior_label + " (" + d.confidence + "%)", "ok");

  // Fill stat cards
  document.getElementById("sP").textContent = d.total_packets;
  document.getElementById("sB").textContent = fmt(d.total_bytes);
  document.getElementById("sPr").textContent = d.top_protocol;
  document.getElementById("sBh").textContent = d.behavior_label;
  document.getElementById("sCf").textContent = "CONFIDENCE: " + d.confidence + "%";
  document.getElementById("sI").textContent = d.unique_ips.length;
  document.getElementById("sA").textContent = Math.round(d.mean_packet_size);

  // Show stats and actions
  document.getElementById("stats").classList.add("on");
  document.getElementById("acts").classList.add("on");

  // ✅ Save parsed data object — NOT the raw response
  sessionStorage.setItem("fpData", JSON.stringify(d));

  const btn = document.getElementById("capBtn");
  btn.disabled = false;
  btn.textContent = "▶ INITIATE CAPTURE SEQUENCE";
}

function reset() {
  document.getElementById("urlInput").value = "";
  document.getElementById("term").innerHTML = "";
  document.getElementById("term").classList.remove("on");
  document.getElementById("stats").classList.remove("on");
  document.getElementById("acts").classList.remove("on");
  document.getElementById("prog").classList.remove("on");
  document.getElementById("progFill").style.width = "0%";
}