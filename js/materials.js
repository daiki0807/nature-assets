import * as THREE from 'three';

function createRng(seed = 4242) {
  let s = seed >>> 0;
  return () => {
    s = (s * 1664525 + 1013904223) >>> 0;
    return s / 4294967296;
  };
}

/**
 * Converts a grayscale height canvas into a tangent-space normal map CanvasTexture (Sobel filter).
 */
function heightCanvasToNormalTexture(heightCanvas, strength = 2.8, repeatX = 1, repeatY = 1) {
  const w = heightCanvas.width;
  const h = heightCanvas.height;
  const src = heightCanvas.getContext('2d').getImageData(0, 0, w, h).data;

  const outCanvas = document.createElement('canvas');
  outCanvas.width = w;
  outCanvas.height = h;
  const outCtx = outCanvas.getContext('2d');
  const outImg = outCtx.createImageData(w, h);
  const dst = outImg.data;

  const sample = (x, y) => {
    const wx = ((x % w) + w) % w;
    const wy = ((y % h) + h) % h;
    return src[(wy * w + wx) * 4] / 255.0;
  };

  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      const tl = sample(x - 1, y - 1);
      const t = sample(x, y - 1);
      const tr = sample(x + 1, y - 1);
      const l = sample(x - 1, y);
      const r = sample(x + 1, y);
      const bl = sample(x - 1, y + 1);
      const b = sample(x, y + 1);
      const br = sample(x + 1, y + 1);

      const dx = (tr + 2 * r + br - (tl + 2 * l + bl)) * strength;
      const dy = (bl + 2 * b + br - (tl + 2 * t + tr)) * strength;
      const dz = 1.0;

      const inv = 1.0 / Math.sqrt(dx * dx + dy * dy + dz * dz);
      const idx = (y * w + x) * 4;
      dst[idx] = Math.round((-dx * inv * 0.5 + 0.5) * 255);
      dst[idx + 1] = Math.round((dy * inv * 0.5 + 0.5) * 255);
      dst[idx + 2] = Math.round((dz * inv * 0.5 + 0.5) * 255);
      dst[idx + 3] = 255;
    }
  }
  outCtx.putImageData(outImg, 0, 0);

  const tex = new THREE.CanvasTexture(outCanvas);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(repeatX, repeatY);
  tex.anisotropy = 4;
  return tex;
}

/**
 * Generates deeply furrowed organic tree bark PBR texture set (albedo + normal + roughness).
 */
function createBarkSet({ baseRgb, furrowRgb, lenticels = false, mossHint = false, seed = 10, repeatX = 2, repeatY = 3 }) {
  const size = 256;
  const cCanvas = document.createElement('canvas');
  const hCanvas = document.createElement('canvas');
  [cCanvas, hCanvas].forEach((cv) => {
    cv.width = size;
    cv.height = size;
  });
  const cCtx = cCanvas.getContext('2d');
  const hCtx = hCanvas.getContext('2d');
  const rand = createRng(seed);

  cCtx.fillStyle = `rgb(${baseRgb[0]},${baseRgb[1]},${baseRgb[2]})`;
  cCtx.fillRect(0, 0, size, size);
  hCtx.fillStyle = '#a0a0a0';
  hCtx.fillRect(0, 0, size, size);

  // Vertical bark ridges & deep dark fissures
  for (let i = 0; i < 220; i++) {
    const x = rand() * size;
    const isRidge = rand() > 0.45;
    const width = 2 + rand() * 7;
    cCtx.strokeStyle = isRidge
      ? `rgba(${baseRgb[0] + 22},${baseRgb[1] + 18},${baseRgb[2] + 14},0.55)`
      : `rgba(${furrowRgb[0]},${furrowRgb[1]},${furrowRgb[2]},0.75)`;
    cCtx.lineWidth = width;
    hCtx.strokeStyle = isRidge ? 'rgba(235,235,235,0.65)' : 'rgba(30,30,30,0.8)';
    hCtx.lineWidth = width;

    cCtx.beginPath();
    hCtx.beginPath();
    cCtx.moveTo(x, 0);
    hCtx.moveTo(x, 0);
    let cx = x;
    for (let y = 0; y <= size; y += 24) {
      cx += (rand() - 0.5) * 5;
      cCtx.lineTo(cx, y);
      hCtx.lineTo(cx, y);
    }
    cCtx.stroke();
    hCtx.stroke();
  }

  // Characteristic horizontal Sakura bark lenticels (皮目)
  if (lenticels) {
    for (let i = 0; i < 85; i++) {
      const x = rand() * size;
      const y = rand() * size;
      const len = 12 + rand() * 28;
      cCtx.fillStyle = 'rgba(176, 138, 122, 0.55)';
      cCtx.fillRect(x, y, len, 2.2);
      hCtx.fillStyle = 'rgba(245, 245, 245, 0.65)';
      hCtx.fillRect(x, y, len, 2.2);
    }
  }

  // Subtle forest moss speckles on bark
  if (mossHint) {
    for (let i = 0; i < 45; i++) {
      const x = rand() * size;
      const y = rand() * size;
      const r = 4 + rand() * 12;
      cCtx.fillStyle = 'rgba(72, 102, 54, 0.25)';
      cCtx.beginPath();
      cCtx.arc(x, y, r, 0, Math.PI * 2);
      cCtx.fill();
    }
  }

  const map = new THREE.CanvasTexture(cCanvas);
  map.colorSpace = THREE.SRGBColorSpace;
  map.wrapS = map.wrapT = THREE.RepeatWrapping;
  map.repeat.set(repeatX, repeatY);
  map.anisotropy = 4;

  const normalMap = heightCanvasToNormalTexture(hCanvas, 3.4, repeatX, repeatY);
  return { map, normalMap };
}

/**
 * Generates lush multi-layered leaf / blossom cluster PBR textures (albedo + normal).
 */
function createFoliageSet({ palette, leafW = 10, leafH = 18, count = 650, seed = 33, repeat = 2 }) {
  const size = 256;
  const cCanvas = document.createElement('canvas');
  const hCanvas = document.createElement('canvas');
  [cCanvas, hCanvas].forEach((cv) => {
    cv.width = size;
    cv.height = size;
  });
  const cCtx = cCanvas.getContext('2d');
  const hCtx = hCanvas.getContext('2d');
  const rand = createRng(seed);

  // Shaded inner canopy base
  cCtx.fillStyle = palette[0];
  cCtx.fillRect(0, 0, size, size);
  hCtx.fillStyle = '#383838';
  hCtx.fillRect(0, 0, size, size);

  for (let i = 0; i < count; i++) {
    const x = rand() * size;
    const y = rand() * size;
    const angle = rand() * Math.PI * 2;
    const scale = 0.65 + rand() * 0.75;
    const col = palette[Math.floor(rand() * palette.length)];
    const hVal = Math.round(90 + rand() * 165);

    // Draw wrapped across edges for seamless tiling
    for (const ox of [-size, 0, size]) {
      for (const oy of [-size, 0, size]) {
        const px = x + ox;
        const py = y + oy;
        if (px < -30 || px > size + 30 || py < -30 || py > size + 30) continue;

        cCtx.save();
        cCtx.translate(px, py);
        cCtx.rotate(angle);
        cCtx.fillStyle = col;
        cCtx.beginPath();
        cCtx.ellipse(0, 0, (leafW * scale) / 2, (leafH * scale) / 2, 0, 0, Math.PI * 2);
        cCtx.fill();
        cCtx.restore();

        hCtx.save();
        hCtx.translate(px, py);
        hCtx.rotate(angle);
        hCtx.fillStyle = `rgb(${hVal},${hVal},${hVal})`;
        hCtx.beginPath();
        hCtx.ellipse(0, 0, (leafW * scale) / 2, (leafH * scale) / 2, 0, 0, Math.PI * 2);
        hCtx.fill();
        hCtx.restore();
      }
    }
  }

  const map = new THREE.CanvasTexture(cCanvas);
  map.colorSpace = THREE.SRGBColorSpace;
  map.wrapS = map.wrapT = THREE.RepeatWrapping;
  map.repeat.set(repeat, repeat);
  map.anisotropy = 4;

  const normalMap = heightCanvasToNormalTexture(hCanvas, 2.8, repeat, repeat);
  return { map, normalMap };
}

/**
 * Generates weathered granite rock PBR texture set with mineral speckles & fractures.
 */
function createGraniteRockSet(seed = 88) {
  const size = 256;
  const cCanvas = document.createElement('canvas');
  const hCanvas = document.createElement('canvas');
  [cCanvas, hCanvas].forEach((cv) => {
    cv.width = size;
    cv.height = size;
  });
  const cCtx = cCanvas.getContext('2d');
  const hCtx = hCanvas.getContext('2d');
  const rand = createRng(seed);

  cCtx.fillStyle = '#6f7378';
  cCtx.fillRect(0, 0, size, size);
  hCtx.fillStyle = '#808080';
  hCtx.fillRect(0, 0, size, size);

  // Coarse mineral mottling
  for (let i = 0; i < 420; i++) {
    const x = rand() * size;
    const y = rand() * size;
    const r = 4 + rand() * 18;
    const v = Math.round(78 + rand() * 68);
    cCtx.fillStyle = `rgba(${v},${v + 2},${v + 1},0.35)`;
    cCtx.beginPath();
    cCtx.arc(x, y, r, 0, Math.PI * 2);
    cCtx.fill();

    const hv = Math.round(60 + rand() * 140);
    hCtx.fillStyle = `rgba(${hv},${hv},${hv},0.4)`;
    hCtx.beginPath();
    hCtx.arc(x, y, r, 0, Math.PI * 2);
    hCtx.fill();
  }

  // Fine granite grain speckles
  for (let i = 0; i < 3800; i++) {
    const x = rand() * size;
    const y = rand() * size;
    const dark = rand() > 0.45;
    cCtx.fillStyle = dark ? 'rgba(30,32,36,0.45)' : 'rgba(215,218,220,0.35)';
    cCtx.fillRect(x, y, 2, 2);
    hCtx.fillStyle = dark ? 'rgba(40,40,40,0.45)' : 'rgba(220,220,220,0.45)';
    hCtx.fillRect(x, y, 2, 2);
  }

  // Rock fractures
  for (let i = 0; i < 16; i++) {
    let x = rand() * size;
    let y = rand() * size;
    cCtx.strokeStyle = 'rgba(28,30,33,0.65)';
    cCtx.lineWidth = 1.5;
    hCtx.strokeStyle = 'rgba(15,15,15,0.85)';
    hCtx.lineWidth = 2.0;
    cCtx.beginPath();
    hCtx.beginPath();
    cCtx.moveTo(x, y);
    hCtx.moveTo(x, y);
    for (let s = 0; s < 6; s++) {
      x += (rand() - 0.5) * 44;
      y += (rand() - 0.5) * 44;
      cCtx.lineTo(x, y);
      hCtx.lineTo(x, y);
    }
    cCtx.stroke();
    hCtx.stroke();
  }

  const map = new THREE.CanvasTexture(cCanvas);
  map.colorSpace = THREE.SRGBColorSpace;
  map.wrapS = map.wrapT = THREE.RepeatWrapping;
  map.repeat.set(2, 2);
  map.anisotropy = 4;

  const normalMap = heightCanvasToNormalTexture(hCanvas, 3.6, 2, 2);
  return { map, normalMap };
}

/**
 * Generates glossy Japanese bamboo culm texture with vertical grain.
 */
function createBambooSet() {
  const size = 256;
  const cCanvas = document.createElement('canvas');
  const hCanvas = document.createElement('canvas');
  [cCanvas, hCanvas].forEach((cv) => {
    cv.width = size;
    cv.height = size;
  });
  const cCtx = cCanvas.getContext('2d');
  const hCtx = hCanvas.getContext('2d');
  const rand = createRng(77);

  cCtx.fillStyle = '#4e7c38';
  cCtx.fillRect(0, 0, size, size);
  hCtx.fillStyle = '#808080';
  hCtx.fillRect(0, 0, size, size);

  for (let i = 0; i < 160; i++) {
    const x = rand() * size;
    const bright = rand() > 0.5;
    cCtx.fillStyle = bright ? 'rgba(130, 178, 86, 0.25)' : 'rgba(38, 66, 26, 0.25)';
    cCtx.fillRect(x, 0, 1.5 + rand() * 2, size);
    hCtx.fillStyle = bright ? 'rgba(160,160,160,0.35)' : 'rgba(95,95,95,0.35)';
    hCtx.fillRect(x, 0, 1.5, size);
  }

  const map = new THREE.CanvasTexture(cCanvas);
  map.colorSpace = THREE.SRGBColorSpace;
  map.wrapS = map.wrapT = THREE.RepeatWrapping;

  const normalMap = heightCanvasToNormalTexture(hCanvas, 1.5);
  return { map, normalMap };
}

/**
 * Shared photorealistic PBR material library for all 6 nature 3D assets.
 */
export function createNatureMaterials() {
  const barkBroadleaf = createBarkSet({
    baseRgb: [96, 76, 58],
    furrowRgb: [44, 34, 26],
    mossHint: true,
    seed: 11,
  });
  const barkCedar = createBarkSet({
    baseRgb: [108, 64, 46],
    furrowRgb: [48, 26, 18],
    seed: 12,
    repeatX: 2,
    repeatY: 4,
  });
  const barkSakura = createBarkSet({
    baseRgb: [82, 60, 56],
    furrowRgb: [38, 26, 26],
    lenticels: true,
    seed: 13,
  });
  const bamboo = createBambooSet();
  const granite = createGraniteRockSet(88);

  const foliageBroadleaf = createFoliageSet({
    palette: ['#23451d', '#2f5c26', '#3d7430', '#4f8a3c', '#69a148'],
    leafW: 11,
    leafH: 18,
    count: 720,
    seed: 21,
    repeat: 2,
  });
  const foliageCedar = createFoliageSet({
    palette: ['#15301a', '#1d4023', '#27522c', '#336636'],
    leafW: 6,
    leafH: 20,
    count: 850,
    seed: 22,
    repeat: 3,
  });
  const foliageSakura = createFoliageSet({
    palette: ['#d98ca3', '#f2b8cb', '#fad2e0', '#ffe8f0', '#fff5f8'],
    leafW: 12,
    leafH: 14,
    count: 780,
    seed: 23,
    repeat: 2,
  });
  const foliageBamboo = createFoliageSet({
    palette: ['#2f5922', '#44782f', '#5c943e', '#76ab4d'],
    leafW: 5,
    leafH: 24,
    count: 680,
    seed: 24,
    repeat: 2,
  });
  const moss = createFoliageSet({
    palette: ['#2d4a1e', '#3c6326', '#527d32', '#6a963f'],
    leafW: 6,
    leafH: 6,
    count: 950,
    seed: 25,
    repeat: 3,
  });
  const hydrangeaBlue = createFoliageSet({
    palette: ['#3b63b8', '#5685e0', '#7ca8f5', '#a9c7ff', '#6b78d6'],
    leafW: 12,
    leafH: 12,
    count: 550,
    seed: 26,
    repeat: 2,
  });
  const hydrangeaViolet = createFoliageSet({
    palette: ['#694cb5', '#8768d6', '#ab8ef0', '#cbb4ff', '#d68ec2'],
    leafW: 12,
    leafH: 12,
    count: 550,
    seed: 27,
    repeat: 2,
  });
  const forestFloor = createFoliageSet({
    palette: ['#353d28', '#444e32', '#4f4634', '#3f522d', '#5d533d'],
    leafW: 9,
    leafH: 14,
    count: 850,
    seed: 28,
    repeat: 16,
  });

  return {
    barkBroadleaf: new THREE.MeshStandardMaterial({
      name: 'Mat_Bark_Broadleaf',
      map: barkBroadleaf.map,
      normalMap: barkBroadleaf.normalMap,
      normalScale: new THREE.Vector2(1.3, 1.3),
      roughness: 0.92,
      metalness: 0.0,
    }),

    barkCedar: new THREE.MeshStandardMaterial({
      name: 'Mat_Bark_Cedar',
      map: barkCedar.map,
      normalMap: barkCedar.normalMap,
      normalScale: new THREE.Vector2(1.4, 1.4),
      roughness: 0.9,
      metalness: 0.0,
    }),

    barkSakura: new THREE.MeshStandardMaterial({
      name: 'Mat_Bark_Sakura',
      map: barkSakura.map,
      normalMap: barkSakura.normalMap,
      normalScale: new THREE.Vector2(1.2, 1.2),
      roughness: 0.82,
      metalness: 0.02,
    }),

    bambooCulm: new THREE.MeshStandardMaterial({
      name: 'Mat_Bamboo_Culm',
      map: bamboo.map,
      normalMap: bamboo.normalMap,
      normalScale: new THREE.Vector2(0.8, 0.8),
      roughness: 0.34,
      metalness: 0.05,
    }),

    bambooNode: new THREE.MeshStandardMaterial({
      name: 'Mat_Bamboo_Node',
      color: 0x8ea862,
      roughness: 0.55,
      metalness: 0.02,
    }),

    foliageBroadleaf: new THREE.MeshStandardMaterial({
      name: 'Mat_Foliage_Broadleaf',
      map: foliageBroadleaf.map,
      normalMap: foliageBroadleaf.normalMap,
      normalScale: new THREE.Vector2(1.25, 1.25),
      roughness: 0.78,
      metalness: 0.0,
    }),

    foliageCedar: new THREE.MeshStandardMaterial({
      name: 'Mat_Foliage_Cedar',
      map: foliageCedar.map,
      normalMap: foliageCedar.normalMap,
      normalScale: new THREE.Vector2(1.35, 1.35),
      roughness: 0.84,
      metalness: 0.0,
    }),

    foliageSakura: new THREE.MeshStandardMaterial({
      name: 'Mat_Foliage_Sakura',
      map: foliageSakura.map,
      normalMap: foliageSakura.normalMap,
      normalScale: new THREE.Vector2(1.0, 1.0),
      roughness: 0.68,
      metalness: 0.0,
    }),

    foliageBamboo: new THREE.MeshStandardMaterial({
      name: 'Mat_Foliage_Bamboo',
      map: foliageBamboo.map,
      normalMap: foliageBamboo.normalMap,
      normalScale: new THREE.Vector2(1.1, 1.1),
      roughness: 0.62,
      metalness: 0.02,
      side: THREE.DoubleSide,
    }),

    graniteRock: new THREE.MeshStandardMaterial({
      name: 'Mat_Granite_Rock',
      map: granite.map,
      normalMap: granite.normalMap,
      normalScale: new THREE.Vector2(1.45, 1.45),
      roughness: 0.86,
      metalness: 0.04,
    }),

    forestMoss: new THREE.MeshStandardMaterial({
      name: 'Mat_Forest_Moss',
      map: moss.map,
      normalMap: moss.normalMap,
      normalScale: new THREE.Vector2(1.4, 1.4),
      roughness: 0.95,
      metalness: 0.0,
    }),

    hydrangeaBlue: new THREE.MeshStandardMaterial({
      name: 'Mat_Hydrangea_Blue',
      map: hydrangeaBlue.map,
      normalMap: hydrangeaBlue.normalMap,
      normalScale: new THREE.Vector2(1.2, 1.2),
      roughness: 0.65,
      metalness: 0.0,
    }),

    hydrangeaViolet: new THREE.MeshStandardMaterial({
      name: 'Mat_Hydrangea_Violet',
      map: hydrangeaViolet.map,
      normalMap: hydrangeaViolet.normalMap,
      normalScale: new THREE.Vector2(1.2, 1.2),
      roughness: 0.65,
      metalness: 0.0,
    }),

    soilMound: new THREE.MeshStandardMaterial({
      name: 'Mat_Soil_Mound',
      color: 0x4a3b2c,
      normalMap: granite.normalMap,
      normalScale: new THREE.Vector2(0.9, 0.9),
      roughness: 0.95,
      metalness: 0.0,
    }),

    grassBlade: new THREE.MeshStandardMaterial({
      name: 'Mat_Grass_Blade',
      color: 0x4e7d32,
      roughness: 0.72,
      metalness: 0.0,
      side: THREE.DoubleSide,
    }),

    forestGround: new THREE.MeshStandardMaterial({
      name: 'Mat_Forest_Ground',
      map: forestFloor.map,
      normalMap: forestFloor.normalMap,
      normalScale: new THREE.Vector2(0.85, 0.85),
      roughness: 0.94,
      metalness: 0.0,
    }),
  };
}
