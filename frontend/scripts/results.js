const cd = document.getElementById("cd"),
  cr = document.getElementById("cr"),
  cr2 = document.getElementById("cr2");
let mx = 0,
  my = 0,
  rx = 0,
  ry = 0,
  rx2 = 0,
  ry2 = 0;
document.addEventListener("mousemove", (e) => {
  mx = e.clientX;
  my = e.clientY;
  cd.style.left = mx + "px";
  cd.style.top = my + "px";
});
(function loop() {
  rx += (mx - rx) * 0.13;
  ry += (my - ry) * 0.13;
  rx2 += (mx - rx2) * 0.06;
  ry2 += (my - ry2) * 0.06;
  cr.style.left = rx + "px";
  cr.style.top = ry + "px";
  cr2.style.left = rx2 + "px";
  cr2.style.top = ry2 + "px";
  requestAnimationFrame(loop);
})();

Chart.defaults.color = "rgba(241,241,241,0.4)";
Chart.defaults.borderColor = "rgba(123,44,191,0.2)";
Chart.defaults.font = { family: "'Space Mono',monospace", size: 10 };

const COLS = [
  "#7B2CBF",
  "#00F5D4",
  "#FF006E",
  "#9B3CEF",
  "#00C4AA",
  "#FF4D9E",
  "#5B1C8F",
];

function fmt(b) {
  if (b > 1048576) return (b / 1048576).toFixed(1) + "MB";
  if (b > 1024) return (b / 1024).toFixed(1) + "KB";
  return b + "B";
}

function demo() {
  return {
    site_url: "https://www.google.com/",
    total_packets: 117,
    total_bytes: 84523,
    top_protocol: "HTTPS",
    unique_ips: [
      "142.250.202.106",
      "8.8.8.8",
      "142.251.153.119",
      "216.58.200.1",
    ],
    dns_queries: ["www.google.com", "fonts.googleapis.com", "apis.google.com"],
    mean_packet_size: 722.4,
    max_packet_size: 1514,
    min_packet_size: 54,
    packet_sizes: [
      54, 120, 340, 1514, 892, 54, 420, 66, 1514, 230, 88, 540, 1024, 78, 340,
      54, 1200, 900, 450, 300, 180, 600, 88, 1400, 320,
    ],
    inter_arrival_times: [
      0.002, 0.0005, 0.001, 0.0003, 0.002, 0.004, 0.0001, 0.003, 0.0008, 0.002,
      0.001, 0.0005, 0.003, 0.0002, 0.001, 0.004, 0.0006,
    ],
    protocol_distribution: {
      TCP: 12.3,
      UDP: 8.5,
      DNS: 10.2,
      ICMP: 0,
      ARP: 2.1,
      HTTPS: 64.9,
      HTTP: 2.0,
    },
    behavior_label: "API-Heavy",
    confidence: 75.0,
    capture_timestamp: new Date().toISOString(),
  };
}

window.onload = () => {
  const raw = sessionStorage.getItem("fpData");
  load(raw ? JSON.parse(raw) : demo());
};

function load(d) {
  document.getElementById("rUrl").textContent = "› " + d.site_url;
  document.getElementById("rTs").textContent = d.capture_timestamp;
  document.getElementById("bLab").textContent = d.behavior_label;
  document.getElementById("bUrl").textContent = d.site_url;
  document.getElementById("bBadge").textContent = d.behavior_label;
  document.getElementById("bConf").textContent = d.confidence + "% CONFIDENCE";
  document.getElementById("sP").textContent = d.total_packets;
  document.getElementById("sB").textContent = fmt(d.total_bytes);
  document.getElementById("sM").textContent = Math.round(d.mean_packet_size);
  document.getElementById("sX").textContent = d.max_packet_size;
  document.getElementById("sN").textContent = d.min_packet_size;
  document.getElementById("sI").textContent = d.unique_ips.length;
  document.getElementById("sD").textContent = d.dns_queries.length;
  document.getElementById("sT").textContent = d.top_protocol;

  // Protocol doughnut
  const pr = d.protocol_distribution;
  const pKeys = Object.keys(pr).filter((k) => pr[k] > 0);
  new Chart(document.getElementById("protoChart"), {
    type: "doughnut",
    data: {
      labels: pKeys,
      datasets: [
        {
          data: pKeys.map((k) => pr[k]),
          backgroundColor: COLS,
          borderColor: COLS.map((c) => c + "33"),
          borderWidth: 1,
        },
      ],
    },
    options: {
      plugins: {
        legend: {
          position: "right",
          labels: {
            boxWidth: 10,
            padding: 10,
            color: "rgba(241,241,241,0.5)",
            font: { size: 10, family: "'Space Mono',monospace" },
          },
        },
      },
    },
  });

  // Size histogram
  const sizes =
    d.packet_sizes ||
    Array.from({ length: Math.min(d.total_packets, 40) }, () =>
      Math.max(
        54,
        Math.round(
          d.mean_packet_size + (Math.random() - 0.5) * d.mean_packet_size,
        ),
      ),
    );
  const buckets = {
    "0–100": 0,
    "100–300": 0,
    "300–600": 0,
    "600–900": 0,
    "900–1200": 0,
    "1200+": 0,
  };
  sizes.forEach((s) => {
    if (s < 100) buckets["0–100"]++;
    else if (s < 300) buckets["100–300"]++;
    else if (s < 600) buckets["300–600"]++;
    else if (s < 900) buckets["600–900"]++;
    else if (s < 1200) buckets["900–1200"]++;
    else buckets["1200+"]++;
  });
  new Chart(document.getElementById("sizeChart"), {
    type: "bar",
    data: {
      labels: Object.keys(buckets),
      datasets: [
        {
          data: Object.values(buckets),
          backgroundColor: "rgba(0,245,212,0.25)",
          borderColor: "#00F5D4",
          borderWidth: 1,
        },
      ],
    },
    options: {
      plugins: { legend: { display: false } },
      scales: {
        x: {
          grid: { color: "rgba(123,44,191,0.08)" },
          ticks: { color: "rgba(241,241,241,0.35)" },
        },
        y: {
          grid: { color: "rgba(123,44,191,0.08)" },
          ticks: { color: "rgba(241,241,241,0.35)" },
        },
      },
    },
  });

  // IAT line
  const iats = (d.inter_arrival_times || [])
    .slice(0, 40)
    .map((t) => parseFloat((t * 1000).toFixed(2)));
  new Chart(document.getElementById("iatChart"), {
    type: "line",
    data: {
      labels: iats.map((_, i) => i + 1),
      datasets: [
        {
          data: iats,
          borderColor: "#7B2CBF",
          backgroundColor: "rgba(123,44,191,0.08)",
          borderWidth: 1.5,
          pointRadius: 2,
          pointBackgroundColor: "#7B2CBF",
          tension: 0.35,
          fill: true,
        },
      ],
    },
    options: {
      plugins: { legend: { display: false } },
      scales: {
        x: {
          grid: { color: "rgba(123,44,191,0.06)" },
          ticks: { color: "rgba(241,241,241,0.35)", maxTicksLimit: 10 },
        },
        y: {
          grid: { color: "rgba(123,44,191,0.06)" },
          ticks: { color: "rgba(241,241,241,0.35)" },
        },
      },
    },
  });

  // Lists
  const il = document.getElementById("ipList");
  d.unique_ips.forEach((ip) => {
    const li = document.createElement("li");
    li.textContent = ip;
    il.appendChild(li);
  });
  const dl = document.getElementById("dnsList");
  if (!d.dns_queries.length) {
    const li = document.createElement("li");
    li.textContent = "No DNS queries recorded";
    dl.appendChild(li);
  } else
    d.dns_queries.forEach((q) => {
      const li = document.createElement("li");
      li.textContent = q;
      dl.appendChild(li);
    });
}
