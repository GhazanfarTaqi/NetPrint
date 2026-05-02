console.log("compare.js loaded");


// CURSOR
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

let dur = 10;

function setDur(d, btn) {
  dur = d;
  document
    .querySelectorAll(".dur-btn")
    .forEach((b) => b.classList.remove("dur-sel"));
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

document.getElementById("compareBtn").addEventListener("click", (e) => {
  e.preventDefault();
  startCompare();
});

async function startCompare() {
  const url1 = document.getElementById("url1Input").value.trim();
  const url2 = document.getElementById("url2Input").value.trim();

  if (!url1 || !url2) {
    log("ERROR: Both URLs are required", "err");
    return;
  }

  const btn = document.getElementById("compareBtn");
  btn.disabled = true;
  btn.textContent = "◼ COMPARING...";

  // Reset UI
  document.getElementById("term").innerHTML = "";
  document.getElementById("compareResults").classList.remove("on");
  document.getElementById("prog").classList.add("on");
  document.getElementById("progFill").style.width = "0%";
  document.getElementById("progLbl").textContent = "CAPTURING SITE A...";

  log("SITE A: " + url1);
  log("SITE B: " + url2);
  log("DURATION: " + dur + " SECONDS EACH");
  log("STARTING SEQUENTIAL CAPTURE...");

  // Animate progress — two captures so double duration
  let el = 0;
  const total = dur * 2;
  const capIv = setInterval(() => {
    el++;
    const pct = Math.min(Math.round((el / total) * 90), 90);
    document.getElementById("progFill").style.width = pct + "%";
    document.getElementById("progPct").textContent = pct + "%";
    if (el === 1) log("CAPTURING SITE A...");
    if (el === dur) {
      log("SITE A CAPTURE COMPLETE", "ok");
      log("CAPTURING SITE B...");
      document.getElementById("progLbl").textContent = "CAPTURING SITE B...";
    }
  }, 1000);

  try {
    const response = await fetch("http://127.0.0.1:5000/api/compare", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url1, url2, duration: dur }),
    });

    clearInterval(capIv);

    if (!response.ok) throw new Error(`Server error: ${response.status}`);

    const data = await response.json();
    console.log("Compare response:", data);

    // ✅ Save to sessionStorage and redirect
    // sessionStorage.setItem("compareData", JSON.stringify(data));

    // const a = document.createElement("a");
    // a.href = "compare_results.html";
    // document.body.appendChild(a);
    // a.click()
    // document.body.removeChild(a);  // ← clean up after click
    // return;
    const encoded = encodeURIComponent(JSON.stringify(data));
    window.location.href = `compare_results.html?data=${encoded}`;
  } catch (err) {
    clearInterval(capIv);
    console.error("Compare error:", err);
    log("ERROR: " + err.message, "err");
    btn.disabled = false;
    btn.textContent = "▶ COMPARE SITES";
  }

  btn.disabled = false;
  btn.textContent = "▶ COMPARE SITES";
}

function renderComparison(data) {
  const a = data.site_a;
  const b = data.site_b;
  const diff = data.diff;

  // Site A card
  document.getElementById("aUrl").textContent = a.site_url;
  document.getElementById("aBehavior").textContent = a.behavior_label;
  document.getElementById("aConf").textContent = a.confidence + "% confidence";
  document.getElementById("aPackets").textContent = a.total_packets;
  document.getElementById("aBytes").textContent = fmt(a.total_bytes);
  document.getElementById("aMean").textContent =
    Math.round(a.mean_packet_size) + " B";
  document.getElementById("aIPs").textContent = a.unique_ips.length;
  document.getElementById("aProto").textContent = a.top_protocol;

  // Site B card
  document.getElementById("bUrl").textContent = b.site_url;
  document.getElementById("bBehavior").textContent = b.behavior_label;
  document.getElementById("bConf").textContent = b.confidence + "% confidence";
  document.getElementById("bPackets").textContent = b.total_packets;
  document.getElementById("bBytes").textContent = fmt(b.total_bytes);
  document.getElementById("bMean").textContent =
    Math.round(b.mean_packet_size) + " B";
  document.getElementById("bIPs").textContent = b.unique_ips.length;
  document.getElementById("bProto").textContent = b.top_protocol;

  // Apply diff color coding
  applyDiff("Bytes", diff.total_bytes);
  applyDiff("Packets", diff.total_packets);
  applyDiff("Mean", diff.mean_packet_size);
  applyDiff("IPs", diff.unique_ips);

  // Show results
  document.getElementById("compareResults").classList.add("on");
}

// Colors the higher value red, lower value green
function applyDiff(metric, diffObj) {
  const aEl = document.getElementById("a" + metric);
  const bEl = document.getElementById("b" + metric);

  // Reset
  aEl.classList.remove("higher", "lower");
  bEl.classList.remove("higher", "lower");

  if (diffObj.winner === "a") {
    aEl.classList.add("higher"); // red — more traffic
    bEl.classList.add("lower"); // green — less traffic
  } else if (diffObj.winner === "b") {
    bEl.classList.add("higher");
    aEl.classList.add("lower");
  }
}
