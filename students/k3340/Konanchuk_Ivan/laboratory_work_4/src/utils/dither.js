import { printerSource } from "@/assets/printer-source";

const BAYER_4X4 = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];

export function bayerThreshold(x, y) {
  return (BAYER_4X4[(x & 3) + 4 * (y & 3)] + 0.5) / 16;
}

function isLightTheme() {
  return document.body.classList.contains("light");
}

function makeMaskDataUrl(width, height, cell, densityFn) {
  const canvas = document.createElement("canvas");
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext("2d");
  for (let x = 0; x < width; x += cell) {
    for (let y = 0; y < height; y += cell) {
      if (bayerThreshold(x / cell, y / cell) < densityFn(x / width, y / height)) {
        ctx.fillRect(x, y, cell, cell);
      }
    }
  }
  return `url(${canvas.toDataURL()})`;
}

// Генерируем общие Bayer 4x4 текстуры 2x2 пикселя один раз для кнопок и полос прогресса.
export function initDitherTextures() {
  const states = [
    ["idle", 0],
    ["hover", -0.19],
    ["press", 0.39],
  ];
  for (const [state, offset] of states) {
    const url = makeMaskDataUrl(8, 48, 2, (_, y) => 0.1 + 0.77 * Math.abs(2 * y - 1) ** 2 + offset);
    document.body.style.setProperty(`--grain-${state}`, url);
  }
  const hatch = makeMaskDataUrl(8, 8, 2, (x, y) => ((x + y) % 1 === 0 ? 1 : 0));
  document.body.style.setProperty("--hatch", hatch);
}

// Для каждого заполнения прогресс-бара строим точную 2px-маску по текущей ширине.
let stripObserver = null;

function getStripObserver() {
  if (stripObserver) return stripObserver;
  const canvas = document.createElement("canvas");
  const ctx = canvas.getContext("2d");
  stripObserver = new ResizeObserver((entries) => {
    for (const entry of entries) {
      const width = 2 * Math.ceil(entry.contentRect.width / 2);
      if (!width) continue;
      canvas.width = width;
      canvas.height = 8;
      ctx.clearRect(0, 0, width, 8);
      for (let x = 0; x < width; x += 2) {
        for (let y = 0; y < 8; y += 2) {
          const density = 0.08 + 0.64 * (x / width) ** 1.25;
          if (bayerThreshold(x / 2, y / 2) < density) {
            ctx.fillRect(x, y, 2, 2);
          }
        }
      }
      entry.target.style.setProperty("--grain", `url(${canvas.toDataURL()})`);
    }
  });
  return stripObserver;
}

export function observeBarElement(el) {
  if (!el) return () => {};
  const obs = getStripObserver();
  obs.observe(el);
  return () => obs.unobserve(el);
}

// Общий менеджер интерактивных canvas-слоёв (3D-принтер и футер PRINTSTUDIO).
const registeredLayers = new Set();
const pointer = { x: 0, y: 0, inside: false };
let pendingFrame = 0;
let listenersBound = false;
const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

function fitCanvas(canvas, scale = 1) {
  canvas.width = Math.ceil(canvas.clientWidth / scale);
  canvas.height = Math.ceil(canvas.clientHeight / scale);
  return canvas.getContext("2d", { willReadFrequently: true });
}

function rasterizeCanvas(canvas, step, prepare, isWordmark) {
  const ctx = fitCanvas(canvas, step);
  const w = canvas.width;
  const h = canvas.height;
  if (!w || !h) return null;
  const crop = prepare(ctx, w, h);
  const paper = isLightTheme();
  const frame = ctx.getImageData(0, 0, w, h);
  const ink = new Float32Array(w * h);
  const marks = new Uint8Array(w * h);
  const levels = new Float32Array(w * h);
  const pixels = frame.data;

  for (let y = 0, k = 0; y < h; y++) {
    for (let x = 0; x < w; x++, k++) {
      const i = 4 * k;
      levels[k] = bayerThreshold(x, y);
      if (isWordmark) {
        marks[k] = pixels[i + 3];
        ink[k] = 0.56 - (0.43 * y) / h;
      } else {
        const r = pixels[i];
        const g = pixels[i + 1];
        const b = pixels[i + 2];
        const px = (x - crop.left) / crop.width;
        const py = (y - crop.top) / crop.height;
        if (py > 0.56 || (py > 0.49 && Math.abs(px - 0.586) < 0.036)) continue;
        const u = x / w;
        const fade = Math.min(1, u * 2.9, (1 - u) * 7);
        const brightness = Math.max(0, ((r + g + b) / 3 - 16) / 239) ** 0.71;
        let tone = brightness;
        if (paper) {
          const carriage = px > 0.411 && px < 0.761 && py < 0.502;
          tone = carriage ? 0.9 - 0.86 * brightness : tone * 0.74;
        }
        ink[k] = tone * fade * fade * (3 - 2 * fade);
        marks[k] = 1;
      }
    }
  }
  return { ctx, w, h, crop, frame, ink, marks, levels, columns: new Float32Array(w) };
}

// Анимация вращающейся ребристой 3D-детали и движущегося сопла.
function createVesselDrawer(buffer) {
  const { w, h, crop, ink, marks } = buffer;
  const headX = Math.round(crop.left + 0.586 * crop.width);
  const headY = Math.round(crop.top + 0.49 * crop.height);
  const rimY = Math.round(crop.top + 0.608 * crop.height);
  const radius = Math.min(0.276 * crop.width, 0.39 * w);
  const cx = headX - 0.19 * radius;
  const tilt = 0.065;
  const count = Math.ceil(radius * 3.5);
  const angles = Array.from({ length: count + 1 }, (_, i) => {
    const a = 2 * Math.PI * (i / count - 0.5);
    return { sin: Math.sin(a), cos: Math.cos(a), angle: 16 * a };
  });
  const depth = new Float32Array(w);
  const start = Math.max(0, headY - 1) * w;
  const fixed = ink.slice(start);
  const paper = isLightTheme();

  return (phase) => {
    ink.set(fixed, start);
    marks.fill(1, start);
    for (let y = Math.floor(rimY - radius * tilt); y < h; y++) {
      depth.fill(-Infinity);
      let lastX = null;
      for (const { sin, cos, angle } of angles) {
        const down = (y - rimY - radius * tilt * cos) / crop.height;
        const wave = angle + phase + 16 * down;
        const flute = Math.cos(wave);
        const slope = -0.39 * Math.sin(wave);
        const r = radius * (0.966 + 1.6 * (down - 0.145) ** 2 + 0.024 * flute);
        const z = r * cos;
        const x = Math.round(cx + r * sin);
        if (lastX === null) {
          lastX = x;
          continue;
        }
        const from = Math.max(0, Math.min(x, lastX));
        const to = Math.min(w - 1, Math.max(x, lastX));
        lastX = x;
        const row = y - rimY - z * tilt;
        if (row < -0.55) continue;
        const norm = Math.sqrt(1 + slope * slope);
        const nx = (sin - slope * cos) / norm;
        const nz = (cos + slope * sin) / norm;
        const diffuse = Math.max(0, nz * 0.79 - nx * 0.61);
        const specular = Math.max(0, nz * 0.94 - nx * 0.34) ** 18;
        const luminance = 0.14 + 0.36 * diffuse + 0.32 * specular + 0.16 * flute;
        let strength = Math.max(0.16, Math.min(0.99, luminance + 0.1));
        if (row < 1.25) strength = 1;
        else if (cos < 0) strength = paper ? 0.7 + 0.06 * flute : 0.22 + 0.08 * flute;
        else if (paper) strength = 1.09 - strength * 0.86;

        for (let u = from; u <= to; u++) {
          if (depth[u] > z) continue;
          depth[u] = z;
          const k = y * w + u;
          marks[k] = 2;
          ink[k] = strength;
        }
      }
    }

    const tip = Math.round(rimY + radius * tilt - 1 - (1 - Math.cos(phase)) * crop.height * 0.012);
    const size = crop.height;
    const base = tip - 0.105 * size;
    for (let y = headY; y <= tip; y++) {
      const v = (y - base) / (0.105 * size);
      const half = Math.max(1, size * (v < 0 ? 0.042 : v < 0.48 ? 0.085 : v < 0.63 ? 0.049 : (0.044 * (1 - v)) / 0.37));
      for (let x = Math.ceil(headX - half); x <= headX + half; x++) {
        if (x < 0 || x >= w || y < 0 || y >= h) continue;
        const d = (x - headX) / half;
        const k = y * w + x;
        let tone = d < -0.56 ? 0.49 : d < -0.36 ? 0.97 : d < 0.42 ? 0.74 : d < 0.71 ? 0.47 : 0.28;
        if (v < 0) tone = 0.32 + 0.3 * Math.cos(d * 4);
        if (y === Math.round(base) || y === Math.round(base + 0.05 * size)) tone = 0.96;
        ink[k] = paper ? 1.08 - tone * 0.83 : tone;
        marks[k] = 1;
      }
    }
    for (let y = tip + 1; y <= rimY + radius * tilt + 1; y++) {
      if (y < 0 || y >= h || headX < 0 || headX >= w) continue;
      marks[y * w + headX] = 2;
      ink[y * w + headX] = 1;
    }
  };
}

function paintLayer(layer) {
  const { buffer, canvas, x, y, amount, isWordmark } = layer;
  if (!buffer) return;
  const { ctx, w, h, frame, ink, marks, levels, columns } = buffer;
  const pixels = frame.data;
  const pale = isLightTheme();
  const neutral = pale ? [42, 45, 46] : [226, 226, 217];
  const vermilion = pale ? [192, 54, 30] : [255, 83, 54];
  const radius = Math.min(layer.radius, canvas.clientWidth * 0.44);
  const sx = canvas.clientWidth / w;
  const sy = canvas.clientHeight / h;

  for (let u = 0; u < w; u++) {
    columns[u] = amount * Math.exp(-(((u * sx - x) / radius) ** 2));
  }
  for (let v = 0, k = 0; v < h; v++) {
    const row = Math.exp(-(((v * sy - y) / (isWordmark ? 135 : 145)) ** 2));
    for (let u = 0; u < w; u++, k++) {
      const i = k * 4;
      const glow = columns[u] * row;
      const t = levels[k];
      if (isWordmark) {
        const shade = pale ? 30 : 235;
        const dense = ink[k] + 0.35 * glow > t;
        pixels[i] = pixels[i + 1] = pixels[i + 2] = shade;
        pixels[i + 3] = marks[k] * (dense ? 0.42 + 0.52 * glow : 0.075 + 0.08 * glow);
      } else {
        const red = marks[k] === 2;
        const density = ink[k] + glow * ink[k] * (1 - ink[k]) * 0.94;
        const rgb = red ? vermilion : neutral;
        pixels[i] = rgb[0];
        pixels[i + 1] = rgb[1];
        pixels[i + 2] = rgb[2];
        pixels[i + 3] = density > t ? 255 : 0;
      }
    }
  }
  ctx.putImageData(frame, 0, 0);
}

function scheduleAnimation() {
  if (!pendingFrame) pendingFrame = requestAnimationFrame(animateLayers);
}

function animateLayers(now) {
  pendingFrame = 0;
  for (const layer of registeredLayers) {
    const target = layer.target;
    if (!target) continue;
    const dt = Math.min(50, now - (layer.time || now - 16));
    layer.time = now;
    const ease = 1 - Math.exp(-dt / 85);
    let moving = false;
    for (const key of ["x", "y", "amount"]) {
      const delta = target[key] - layer[key];
      if (Math.abs(delta) < (key === "amount" ? 0.002 : 0.3)) {
        layer[key] = target[key];
      } else {
        layer[key] += delta * ease;
        moving = true;
      }
    }
    paintLayer(layer);
    if (moving) scheduleAnimation();
    else {
      layer.target = null;
      layer.time = 0;
    }
  }
}

function aimLayers() {
  for (const layer of registeredLayers) {
    const rect = layer.canvas.getBoundingClientRect();
    const x = pointer.x - rect.left;
    const y = pointer.y - rect.top;
    const outside = Math.hypot(Math.max(-x, x - rect.width, 0), Math.max(-y, y - rect.height, 0));
    const proximity = pointer.inside && !reducedMotion.matches ? Math.max(0, 1 - outside / 180) : 0;
    const amount = proximity * proximity * (3 - 2 * proximity);
    if (!amount && !layer.amount && !layer.target) continue;
    if (!layer.amount) {
      layer.x = x;
      layer.y = y;
    }
    layer.target = { x: amount ? x : layer.x, y: amount ? y : layer.y, amount };
    scheduleAnimation();
  }
}

function ensurePointerListeners() {
  if (listenersBound) return;
  listenersBound = true;
  const leave = () => {
    pointer.inside = false;
    aimLayers();
  };
  document.addEventListener(
    "pointermove",
    (e) => {
      if (e.pointerType === "touch") return leave();
      pointer.x = e.clientX;
      pointer.y = e.clientY;
      pointer.inside = true;
      aimLayers();
    },
    { passive: true },
  );
  document.documentElement.addEventListener("pointerleave", leave);
  window.addEventListener("blur", leave);
  window.addEventListener("scroll", aimLayers, { passive: true });
}

export function rebuildAllDitherLayers() {
  for (const layer of registeredLayers) {
    layer.buffer = layer.build();
    layer.amount = 0;
    layer.x = 0;
    layer.y = 0;
    layer.target = null;
    paintLayer(layer);
  }
  aimLayers();
}

export function mountPrinterArt(canvas, onStateChange) {
  ensurePointerListeners();
  const photo = new Image();
  let clock = 0;
  let lastTick = 0;
  let timerId = null;
  let paused = false;
  let visible = true;

  const layer = {
    canvas,
    isWordmark: false,
    radius: 150,
    x: 0,
    y: 0,
    amount: 0,
    target: null,
    time: 0,
    buffer: null,
    build() {
      if (!photo.naturalWidth) return null;
      const buffer = rasterizeCanvas(
        canvas,
        2,
        (ctx, w, h) => {
          const scale = Math.max(w / photo.width, h / photo.height);
          ctx.imageSmoothingQuality = "high";
          const width = photo.width * scale;
          const height = photo.height * scale;
          const left = (w - width) * 0.58;
          const top = (h - height) * 0.64;
          ctx.drawImage(photo, left, top, width, height);
          return { left, top, width, height };
        },
        false,
      );
      if (!buffer) return null;
      buffer.draw = createVesselDrawer(buffer);
      buffer.draw((clock * Math.PI) / 1500);
      return buffer;
    },
  };

  function rebuild() {
    layer.buffer = layer.build();
    paintLayer(layer);
  }

  function updateMotion() {
    clearInterval(timerId);
    timerId = null;
    if (onStateChange) {
      onStateChange({ paused, reduced: reducedMotion.matches });
    }
    if (paused || !visible || reducedMotion.matches || document.hidden) return;
    lastTick = performance.now();
    timerId = setInterval(() => {
      const now = performance.now();
      clock = (clock + now - lastTick) % 3000;
      lastTick = now;
      if (!layer.buffer) return;
      layer.buffer.draw((clock * Math.PI) / 1500);
      paintLayer(layer);
    }, 1000 / 18);
  }

  registeredLayers.add(layer);
  photo.onload = () => {
    rebuild();
    updateMotion();
  };
  photo.src = printerSource;

  const resizeObs = new ResizeObserver(rebuild);
  resizeObs.observe(canvas);
  const intersectionObs = new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    updateMotion();
  });
  intersectionObs.observe(canvas);
  document.addEventListener("visibilitychange", updateMotion);
  reducedMotion.addEventListener("change", updateMotion);

  return {
    togglePause() {
      paused = !paused;
      updateMotion();
    },
    destroy() {
      clearInterval(timerId);
      resizeObs.disconnect();
      intersectionObs.disconnect();
      document.removeEventListener("visibilitychange", updateMotion);
      reducedMotion.removeEventListener("change", updateMotion);
      registeredLayers.delete(layer);
    },
  };
}

export function mountWordmark(canvas, text = "PRINTSTUDIO") {
  ensurePointerListeners();
  const layer = {
    canvas,
    isWordmark: true,
    radius: 195,
    x: 0,
    y: 0,
    amount: 0,
    target: null,
    time: 0,
    buffer: null,
    build() {
      return rasterizeCanvas(
        canvas,
        canvas.clientWidth < 650 ? 1 : 2,
        (ctx, w, h) => {
          ctx.font = "900 100px tektur, sans-serif";
          const metrics = ctx.measureText(text);
          ctx.scale(w / metrics.width, h / metrics.actualBoundingBoxAscent);
          ctx.fillText(text, 0, metrics.actualBoundingBoxAscent);
        },
        true,
      );
    },
  };

  function rebuild() {
    layer.buffer = layer.build();
    paintLayer(layer);
  }

  registeredLayers.add(layer);
  const resizeObs = new ResizeObserver(rebuild);
  resizeObs.observe(canvas);
  document.fonts?.ready.then(rebuild);
  rebuild();

  return {
    destroy() {
      resizeObs.disconnect();
      registeredLayers.delete(layer);
    },
  };
}
