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

// GLOBE
(function () {
  const canvas = document.getElementById("gc");
  const C = { p: "#7B2CBF", c: "#00F5D4", a: "#FF006E" };
  let W,
    H,
    cx,
    cy,
    R,
    ang = 0;
  function resize() {
    const p = canvas.parentElement;
    W = p.offsetWidth;
    H = p.offsetHeight;
    canvas.width = W;
    canvas.height = H;
    cx = W / 2;
    cy = H / 2;
    R = Math.min(W, H) * 0.37;
  }
  resize();
  window.addEventListener("resize", resize);
  const dots = [];
  for (let a = -9; a <= 9; a++)
    for (let b = 0; b < 18; b++)
      dots.push({ lat: ((a / 9) * Math.PI) / 2, lon: (b / 18) * Math.PI * 2 });
  const arcs = Array.from({ length: 8 }, () => mkArc());
  function mkArc() {
    return {
      lat1: (Math.random() - 0.5) * 1.4,
      lon1: Math.random() * Math.PI * 2,
      lat2: (Math.random() - 0.5) * 1.4,
      lon2: Math.random() * Math.PI * 2,
      t: Math.random(),
      sp: 0.002 + Math.random() * 0.003,
      col: Math.random() > 0.5 ? C.c : C.a,
    };
  }
  function proj(lat, lon, rot) {
    const x = Math.cos(lat) * Math.sin(lon + rot),
      y = Math.sin(lat),
      z = Math.cos(lat) * Math.cos(lon + rot);
    return { sx: cx + R * x, sy: cy - R * y, z };
  }
  function drawGrid(ctx, rot, isLat, N, M) {
    for (let i = 0; i < N; i++) {
      const pts = [];
      for (let j = 0; j <= M; j++) {
        const lat = isLat
          ? (i / (N - 1)) * Math.PI - Math.PI / 2
          : (j / M) * Math.PI - Math.PI / 2;
        const lon = isLat ? (j / M) * Math.PI * 2 : (i / N) * Math.PI * 2;
        pts.push(proj(lat, lon, rot));
      }
      const bk = pts.filter((p) => p.z < 0),
        fr = pts.filter((p) => p.z >= 0);
      [
        [bk, "rgba(123,44,191,0.1)", 0.4],
        [fr, "rgba(123,44,191,0.5)", 0.65],
      ].forEach(([ps, col, lw]) => {
        if (ps.length < 2) return;
        ctx.beginPath();
        ps.forEach((p, k) =>
          k ? ctx.lineTo(p.sx, p.sy) : ctx.moveTo(p.sx, p.sy),
        );
        ctx.strokeStyle = col;
        ctx.lineWidth = lw;
        ctx.stroke();
      });
    }
  }
  function frame() {
    const ctx = canvas.getContext("2d");
    ctx.clearRect(0, 0, W, H);
    const rot = ang;
    // Orbital rings
    [
      [R + 6, "rgba(123,44,191,0.22)"],
      [R + 22, "rgba(0,245,212,0.08)"],
      [R + 44, "rgba(255,0,110,0.05)"],
    ].forEach(([r, s]) => {
      ctx.beginPath();
      ctx.arc(cx, cy, r, 0, Math.PI * 2);
      ctx.strokeStyle = s;
      ctx.lineWidth = 1;
      ctx.stroke();
    });
    drawGrid(ctx, rot, true, 10, 80);
    drawGrid(ctx, rot, false, 14, 80);
    // Dots
    dots.forEach((d) => {
      const p = proj(d.lat, d.lon, rot);
      if (p.z < 0.05) return;
      ctx.beginPath();
      ctx.arc(p.sx, p.sy, 0.8 + p.z * 1.5, 0, Math.PI * 2);
      ctx.fillStyle = p.z > 0.6 ? C.c : "rgba(0,245,212,0.4)";
      ctx.globalAlpha = 0.3 + p.z * 0.6;
      ctx.fill();
      ctx.globalAlpha = 1;
    });
    // Arcs
    arcs.forEach((arc) => {
      const lat = arc.lat1 + (arc.lat2 - arc.lat1) * arc.t,
        lon = arc.lon1 + (arc.lon2 - arc.lon1) * arc.t;
      const p = proj(lat, lon, rot);
      if (p.z > 0) {
        const a = Math.sin(arc.t * Math.PI) * 0.9;
        ctx.beginPath();
        ctx.arc(p.sx, p.sy, 2 + p.z * 1.5, 0, Math.PI * 2);
        ctx.fillStyle = arc.col;
        ctx.globalAlpha = a;
        ctx.fill();
        ctx.globalAlpha = 1;
      }
      arc.t += arc.sp;
      if (arc.t > 1) {
        Object.assign(arc, mkArc());
        arc.t = 0;
      }
    });
    // Poles
    [
      { lat: Math.PI / 2, lon: 0 },
      { lat: -Math.PI / 2, lon: 0 },
    ].forEach(({ lat, lon }) => {
      const p = proj(lat, lon, rot);
      if (p.z > 0) {
        ctx.beginPath();
        ctx.arc(p.sx, p.sy, 3.5, 0, Math.PI * 2);
        ctx.fillStyle = C.a;
        ctx.fill();
      }
    });
    ang += 0.0035;
    requestAnimationFrame(frame);
  }
  frame();
})();

function go() {
  const u = document.getElementById("qu").value.trim();
  if (!u) return;
  sessionStorage.setItem("analyzeUrl", u);
  window.location.href = "analyze.html";
}
document.getElementById("qu").addEventListener("keydown", (e) => {
  if (e.key === "Enter") go();
});
