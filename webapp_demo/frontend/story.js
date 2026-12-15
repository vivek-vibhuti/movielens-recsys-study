/* Auto-playing "movie" walkthrough with HUD controls. */
const scenes = [...document.querySelectorAll(".scene")];
const dots = document.getElementById("dots");
const progress = document.getElementById("progress-bar");
const playBtn = document.getElementById("play");

const DURATION = 6500;          // ms per scene
let current = 0;
let playing = true;
let startedAt = 0;
let raf = null;

scenes.forEach((_, i) => {
  const d = document.createElement("i");
  d.onclick = () => go(i);
  dots.appendChild(d);
});

function syncDots() {
  [...dots.children].forEach((d, i) => d.classList.toggle("on", i === current));
}

function go(i) {
  if (i === current) return;
  scenes[current].classList.remove("active");
  scenes[current].classList.add("leaving");
  const old = scenes[current];
  setTimeout(() => old.classList.remove("leaving"), 450);
  current = Math.max(0, Math.min(scenes.length - 1, i));
  scenes[current].classList.add("active");
  syncDots();
  startedAt = performance.now();
}

function tick(now) {
  if (playing) {
    const frac = Math.min(1, (now - startedAt) / DURATION);
    progress.style.width = `${((current + frac) / scenes.length) * 100}%`;
    if (frac >= 1) {
      if (current < scenes.length - 1) go(current + 1);
      else { playing = false; playBtn.textContent = "▶"; }
    }
  }
  raf = requestAnimationFrame(tick);
}

function togglePlay() {
  playing = !playing;
  playBtn.textContent = playing ? "⏸" : "▶";
  startedAt = performance.now();
}

document.getElementById("next").onclick = () => go(current + 1);
document.getElementById("prev").onclick = () => go(current - 1);
playBtn.onclick = togglePlay;
document.addEventListener("keydown", (e) => {
  if (e.key === "ArrowRight") go(current + 1);
  if (e.key === "ArrowLeft") go(current - 1);
  if (e.key === " ") { e.preventDefault(); togglePlay(); }
});

startedAt = performance.now();
syncDots();
raf = requestAnimationFrame(tick);
