console.log("compare_results.js loaded");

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

function fmt(b) {
  if (b > 1048576) return (b / 1048576).toFixed(1) + "MB";
  if (b > 1024) return (b / 1024).toFixed(1) + "KB";
  return b + "B";
}

window.onload = () => {
    const params = new URLSearchParams(window.location.search);
    const raw = params.get("data");
    const data = JSON.parse(decodeURIComponent(raw));
//   const raw = sessionStorage.getItem("compareData");
//   if (!raw) {
    // No data — redirect back
    // window.location.href = "compare.html";
    // return;
//   }

//   const data = JSON.parse(raw);
  render(data);
};

function render(data) {
  const a = data.site_a;
  const b = data.site_b;
  const diff = data.diff;

  // Fill Site A
  document.getElementById("aUrl").textContent = a.site_url;
  document.getElementById("aBehavior").textContent = a.behavior_label;
  document.getElementById("aConf").textContent = a.confidence + "% confidence";
  document.getElementById("aPackets").textContent = a.total_packets;
  document.getElementById("aBytes").textContent = fmt(a.total_bytes);
  document.getElementById("aMean").textContent = Math.round(a.mean_packet_size) + " B";
  document.getElementById("aIPs").textContent = a.unique_ips.length;
  document.getElementById("aProto").textContent = a.top_protocol;
  document.getElementById("aDNS").textContent = a.dns_queries.length;
  document.getElementById("aMax").textContent = a.max_packet_size + " B";
  document.getElementById("aMin").textContent = a.min_packet_size + " B";

  // Fill Site B
  document.getElementById("bUrl").textContent = b.site_url;
  document.getElementById("bBehavior").textContent = b.behavior_label;
  document.getElementById("bConf").textContent = b.confidence + "% confidence";
  document.getElementById("bPackets").textContent = b.total_packets;
  document.getElementById("bBytes").textContent = fmt(b.total_bytes);
  document.getElementById("bMean").textContent = Math.round(b.mean_packet_size) + " B";
  document.getElementById("bIPs").textContent = b.unique_ips.length;
  document.getElementById("bProto").textContent = b.top_protocol;
  document.getElementById("bDNS").textContent = b.dns_queries.length;
  document.getElementById("bMax").textContent = b.max_packet_size + " B";
  document.getElementById("bMin").textContent = b.min_packet_size + " B";

  // Apply diff color coding
  applyDiff("Bytes", diff.total_bytes);
  applyDiff("Packets", diff.total_packets);
  applyDiff("Mean", diff.mean_packet_size);
  applyDiff("IPs", diff.unique_ips);
}

function applyDiff(metric, diffObj) {
  const aEl = document.getElementById("a" + metric);
  const bEl = document.getElementById("b" + metric);

  aEl.classList.remove("higher", "lower");
  bEl.classList.remove("higher", "lower");

  if (diffObj.winner === "a") {
    aEl.classList.add("higher");  // red — more
    bEl.classList.add("lower");   // green — less
  } else if (diffObj.winner === "b") {
    bEl.classList.add("higher");
    aEl.classList.add("lower");
  }
}