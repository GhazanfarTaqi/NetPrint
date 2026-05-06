console.log("compare_results.js loaded");

// ── CURSOR ────────────────────────────────────────────────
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

// ── CHART DEFAULTS ────────────────────────────────────────
Chart.defaults.color = "rgba(241,241,241,0.4)";
Chart.defaults.borderColor = "rgba(123,44,191,0.15)";
Chart.defaults.font = { family: "'Space Mono', monospace", size: 10 };

const C = {
  a: "#00F5D4", b: "#FF006E",
  aDim: "rgba(0,245,212,0.25)",
  bDim: "rgba(255,0,110,0.25)"
};

// ── UTILS ─────────────────────────────────────────────────
function fmt(b) {
  if (b > 1048576) return (b / 1048576).toFixed(1) + "MB";
  if (b > 1024) return (b / 1024).toFixed(1) + "KB";
  return b + "B";
}

function bucket(sizes) {
  const b = { "0–100": 0, "100–300": 0, "300–600": 0, "600–900": 0, "900–1200": 0, "1200+": 0 };
  sizes.forEach(s => {
    if (s < 100) b["0–100"]++;
    else if (s < 300) b["100–300"]++;
    else if (s < 600) b["300–600"]++;
    else if (s < 900) b["600–900"]++;
    else if (s < 1200) b["900–1200"]++;
    else b["1200+"]++;
  });
  return b;
}

function fakeSizes(count, mean) {
  return Array.from({ length: Math.min(count, 60) }, () =>
    Math.max(54, Math.round(mean + (Math.random() - 0.5) * mean))
  );
}

// ── LOAD DATA FROM URL PARAMS ─────────────────────────────
window.onload = () => {
  try {
    const params = new URLSearchParams(window.location.search);
    const raw = params.get("data");

    // if (!raw) {
    //   console.error("No data in URL params — redirecting");
    //   window.location.href = "compare.html";
    //   return;
    // }

    const data = JSON.parse(decodeURIComponent(raw));
    console.log("Compare data from URL:", data);
    render(data);

  } catch (err) {
    console.error("Failed to parse data:", err);
    // window.location.href = "compare.html";
  }
};

// ── RENDER ────────────────────────────────────────────────
function render(data) {
  const a = data.site_a;
  const b = data.site_b;
  const diff = data.diff;

  // Legend
  document.getElementById("legendA").textContent = a.site_url;
  document.getElementById("legendB").textContent = b.site_url;

  // Fingerprint headers
  document.getElementById("aUrl").textContent = a.site_url;
  document.getElementById("aBeh").textContent = a.behavior_label;
  document.getElementById("aConf").textContent = a.confidence + "% confidence";
  document.getElementById("bUrl").textContent = b.site_url;
  document.getElementById("bBeh").textContent = b.behavior_label;
  document.getElementById("bConf").textContent = b.confidence + "% confidence";

  // Stat grid
  document.getElementById("aPackets").textContent = a.total_packets;
  document.getElementById("bPackets").textContent = b.total_packets;
  document.getElementById("aBytes").textContent = fmt(a.total_bytes);
  document.getElementById("bBytes").textContent = fmt(b.total_bytes);
  document.getElementById("aMean").textContent = Math.round(a.mean_packet_size) + "B";
  document.getElementById("bMean").textContent = Math.round(b.mean_packet_size) + "B";
  document.getElementById("aIPs").textContent = a.unique_ips.length;
  document.getElementById("bIPs").textContent = b.unique_ips.length;
  document.getElementById("aMax").textContent = a.max_packet_size + "B";
  document.getElementById("bMax").textContent = b.max_packet_size + "B";
  document.getElementById("aMin").textContent = a.min_packet_size + "B";
  document.getElementById("bMin").textContent = b.min_packet_size + "B";
  document.getElementById("aDNS").textContent = a.dns_queries.length;
  document.getElementById("bDNS").textContent = b.dns_queries.length;
  document.getElementById("aProto").textContent = a.top_protocol;
  document.getElementById("bProto").textContent = b.top_protocol;

  // Diff color coding
  applyDiff("Packets", diff.total_packets);
  applyDiff("Bytes",   diff.total_bytes);
  applyDiff("Mean",    diff.mean_packet_size);
  applyDiff("IPs",     diff.unique_ips);

  // Charts
  buildProtoChart(a, b);
  buildSizeChart(a, b);
  buildIATChart(a, b);
  buildLists(a, b);
}

// ── DIFF COLORING ─────────────────────────────────────────
function applyDiff(metric, diffObj) {
  const aEl = document.getElementById("a" + metric);
  const bEl = document.getElementById("b" + metric);
  aEl.classList.remove("higher", "lower");
  bEl.classList.remove("higher", "lower");
  if (diffObj.winner === "a") {
    aEl.classList.add("higher");
    bEl.classList.add("lower");
  } else if (diffObj.winner === "b") {
    bEl.classList.add("higher");
    aEl.classList.add("lower");
  }
}

// ── CHART 1 — PROTOCOL DISTRIBUTION ──────────────────────
function buildProtoChart(a, b) {
  const protos = ["TCP", "UDP", "DNS", "ICMP", "ARP", "HTTPS", "HTTP"];
  const vA = protos.map(p => a.protocol_distribution[p] || 0);
  const vB = protos.map(p => b.protocol_distribution[p] || 0);

  new Chart(document.getElementById("protoChart"), {
    type: "bar",
    data: {
      labels: protos,
      datasets: [
        { label: "Site A", data: vA, backgroundColor: C.aDim, borderColor: C.a, borderWidth: 1.5 },
        { label: "Site B", data: vB, backgroundColor: C.bDim, borderColor: C.b, borderWidth: 1.5 },
      ],
    },
    options: {
      plugins: {
        legend: { labels: { color: "rgba(241,241,241,0.5)", font: { family: "'Space Mono',monospace", size: 10 }, boxWidth: 10 } }
      },
      scales: {
        x: { grid: { color: "rgba(123,44,191,0.06)" }, ticks: { color: "rgba(241,241,241,0.35)" } },
        y: { grid: { color: "rgba(123,44,191,0.06)" }, ticks: { color: "rgba(241,241,241,0.35)" },
          title: { display: true, text: "%", color: "rgba(241,241,241,0.3)", font: { size: 9 } } },
      },
    },
  });
}

// ── CHART 2 — PACKET SIZE HISTOGRAM ──────────────────────
function buildSizeChart(a, b) {
  const sizesA = a.packet_sizes || fakeSizes(a.total_packets, a.mean_packet_size);
  const sizesB = b.packet_sizes || fakeSizes(b.total_packets, b.mean_packet_size);
  const buckA = bucket(sizesA);
  const buckB = bucket(sizesB);
  const labels = Object.keys(buckA);

  new Chart(document.getElementById("sizeChart"), {
    type: "bar",
    data: {
      labels,
      datasets: [
        { label: "Site A", data: Object.values(buckA), backgroundColor: C.aDim, borderColor: C.a, borderWidth: 1.5 },
        { label: "Site B", data: Object.values(buckB), backgroundColor: C.bDim, borderColor: C.b, borderWidth: 1.5 },
      ],
    },
    options: {
      plugins: {
        legend: { labels: { color: "rgba(241,241,241,0.5)", font: { family: "'Space Mono',monospace", size: 10 }, boxWidth: 10 } }
      },
      scales: {
        x: { grid: { color: "rgba(123,44,191,0.06)" }, ticks: { color: "rgba(241,241,241,0.35)" } },
        y: { grid: { color: "rgba(123,44,191,0.06)" }, ticks: { color: "rgba(241,241,241,0.35)" } },
      },
    },
  });
}

// ── CHART 3 — INTER-ARRIVAL TIMES ────────────────────────
function buildIATChart(a, b) {
  const iatsA = (a.inter_arrival_times || []).slice(0, 40).map(t => parseFloat((t * 1000).toFixed(2)));
  const iatsB = (b.inter_arrival_times || []).slice(0, 40).map(t => parseFloat((t * 1000).toFixed(2)));
  const maxLen = Math.max(iatsA.length, iatsB.length);
  const labels = Array.from({ length: maxLen }, (_, i) => i + 1);

  new Chart(document.getElementById("iatChart"), {
    type: "line",
    data: {
      labels,
      datasets: [
        {
          label: "Site A",
          data: iatsA,
          borderColor: C.a,
          backgroundColor: "rgba(0,245,212,0.06)",
          borderWidth: 1.5,
          pointRadius: 2,
          pointBackgroundColor: C.a,
          tension: 0.35,
          fill: true,
        },
        {
          label: "Site B",
          data: iatsB,
          borderColor: C.b,
          backgroundColor: "rgba(255,0,110,0.06)",
          borderWidth: 1.5,
          pointRadius: 2,
          pointBackgroundColor: C.b,
          tension: 0.35,
          fill: true,
        },
      ],
    },
    options: {
      interaction: { mode: "index", intersect: false },
      plugins: {
        legend: { labels: { color: "rgba(241,241,241,0.5)", font: { family: "'Space Mono',monospace", size: 10 }, boxWidth: 10 } }
      },
      scales: {
        x: { grid: { color: "rgba(123,44,191,0.06)" }, ticks: { color: "rgba(241,241,241,0.35)", maxTicksLimit: 10 },
          title: { display: true, text: "PACKET INDEX", color: "rgba(241,241,241,0.25)", font: { size: 9 } } },
        y: { grid: { color: "rgba(123,44,191,0.06)" }, ticks: { color: "rgba(241,241,241,0.35)" },
          title: { display: true, text: "ms", color: "rgba(241,241,241,0.25)", font: { size: 9 } } },
      },
    },
  });
}

// ── LISTS — IPs and DNS ───────────────────────────────────
function buildLists(a, b) {
  const ipList  = document.getElementById("ipList");
  const dnsList = document.getElementById("dnsList");

  // Merge IPs — tag which site they belong to
  const allIPs = new Map();
  a.unique_ips.forEach(ip => allIPs.set(ip, "a"));
  b.unique_ips.forEach(ip => {
    allIPs.has(ip) ? allIPs.set(ip, "both") : allIPs.set(ip, "b");
  });

  allIPs.forEach((site, ip) => {
    const li = document.createElement("li");
    if (site === "both") {
      li.innerHTML = `<span class="dot-a">◆</span><span>${ip}</span><span class="dot-b">◆</span>`;
    } else if (site === "a") {
      li.innerHTML = `<span class="dot-a">◆</span><span>${ip}</span>`;
    } else {
      li.innerHTML = `<span class="dot-b">◆</span><span>${ip}</span>`;
    }
    ipList.appendChild(li);
  });

  // Merge DNS queries
  const allDNS = new Map();
  a.dns_queries.forEach(q => allDNS.set(q, "a"));
  b.dns_queries.forEach(q => {
    allDNS.has(q) ? allDNS.set(q, "both") : allDNS.set(q, "b");
  });

  if (allDNS.size === 0) {
    const li = document.createElement("li");
    li.innerHTML = `<span class="dot-a">◆</span><span>No DNS queries recorded</span>`;
    dnsList.appendChild(li);
  } else {
    allDNS.forEach((site, q) => {
      const li = document.createElement("li");
      if (site === "both") {
        li.innerHTML = `<span class="dot-a">◆</span><span>${q}</span><span class="dot-b">◆</span>`;
      } else if (site === "a") {
        li.innerHTML = `<span class="dot-a">◆</span><span>${q}</span>`;
      } else {
        li.innerHTML = `<span class="dot-b">◆</span><span>${q}</span>`;
      }
      dnsList.appendChild(li);
    });
  }
}