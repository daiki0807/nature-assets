import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

import { createNatureMaterials } from './materials.js';
import { NATURE_DEFINITIONS } from './parts/index.js';

const viewport = document.getElementById('viewport');
const partButtonsEl = document.getElementById('part-buttons');
const moodButtonsEl = document.getElementById('mood-buttons');
const wireframeToggle = document.getElementById('wireframe-toggle');
const helpersToggle = document.getElementById('helpers-toggle');
const exportBtn = document.getElementById('export-glb-btn');
const exportStatus = document.getElementById('export-status');

const infoTitle = document.getElementById('info-title');
const infoOrigin = document.getElementById('info-origin');
const infoSize = document.getElementById('info-size');
const infoStats = document.getElementById('info-stats');
const infoUsage = document.getElementById('info-usage');

// --- Renderer ---
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.08;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
viewport.appendChild(renderer.domElement);

// --- Scene & Atmospheric Sky Dome ---
const scene = new THREE.Scene();

function createSkyTexture(topHex, midHex, horizonHex, sunGlowRgba) {
  const canvas = document.createElement('canvas');
  canvas.width = 512;
  canvas.height = 256;
  const ctx = canvas.getContext('2d');

  const grad = ctx.createLinearGradient(0, 0, 0, 256);
  grad.addColorStop(0.0, topHex);
  grad.addColorStop(0.45, midHex);
  grad.addColorStop(0.62, horizonHex);
  grad.addColorStop(1.0, '#1e281d');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 512, 256);

  if (sunGlowRgba) {
    const sunGrad = ctx.createRadialGradient(360, 112, 6, 360, 112, 105);
    sunGrad.addColorStop(0, sunGlowRgba);
    sunGrad.addColorStop(1, 'rgba(255, 230, 190, 0)');
    ctx.fillStyle = sunGrad;
    ctx.fillRect(0, 0, 512, 256);
  }

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.mapping = THREE.EquirectangularReflectionMapping;
  return tex;
}

const SKY_TEXTURES = {
  morning: createSkyTexture('#2c527a', '#7aa9c9', '#e3ebd8', 'rgba(255, 245, 210, 0.72)'),
  day: createSkyTexture('#245ea8', '#6da9e6', '#d8ecfc', 'rgba(255, 253, 235, 0.6)'),
  sunset: createSkyTexture('#202c52', '#70587a', '#eb9a68', 'rgba(255, 200, 130, 0.78)'),
};

const pmremGenerator = new THREE.PMREMGenerator(renderer);
scene.environment = pmremGenerator.fromScene(new RoomEnvironment(), 0.04).texture;

// --- Camera & OrbitControls ---
const camera = new THREE.PerspectiveCamera(40, window.innerWidth / window.innerHeight, 0.05, 250);
camera.position.set(14, 9.5, 22);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.07;
controls.minDistance = 1.5;
controls.maxDistance = 80;
controls.maxPolarAngle = Math.PI / 2 - 0.02;
controls.target.set(0, 3.8, 0.5);
controls.update();

// --- Natural Sunlight & Foliage Bounce Lighting ---
const hemiLight = new THREE.HemisphereLight(0xdbeeff, 0x3b4a2e, 0.85);
scene.add(hemiLight);

const sunLight = new THREE.DirectionalLight(0xfff1d6, 3.0);
sunLight.position.set(22, 18, 16);
sunLight.castShadow = true;
sunLight.shadow.mapSize.set(2048, 2048);
sunLight.shadow.camera.near = 1;
sunLight.shadow.camera.far = 90;
sunLight.shadow.camera.left = -22;
sunLight.shadow.camera.right = 22;
sunLight.shadow.camera.top = 22;
sunLight.shadow.camera.bottom = -22;
sunLight.shadow.bias = -0.0004;
sunLight.shadow.normalBias = 0.04;
scene.add(sunLight);

const rimLight = new THREE.DirectionalLight(0x9bd0ff, 0.6);
rimLight.position.set(-18, 12, -16);
scene.add(rimLight);

// --- Forest Ground & Scale Helpers ---
const materials = createNatureMaterials();
const helpersGroup = new THREE.Group();
helpersGroup.name = 'SceneHelpers';

const ground = new THREE.Mesh(new THREE.CircleGeometry(65, 48), materials.forestGround);
ground.rotation.x = -Math.PI / 2;
ground.position.y = -0.01;
ground.receiveShadow = true;
helpersGroup.add(ground);

const gridHelper = new THREE.GridHelper(30, 30, 0x6b8272, 0x3a4a3f);
gridHelper.position.y = 0.005;
gridHelper.material.transparent = true;
gridHelper.material.opacity = 0.24;
helpersGroup.add(gridHelper);

const axesHelper = new THREE.AxesHelper(2.0);
axesHelper.position.y = 0.015;
helpersGroup.add(axesHelper);

scene.add(helpersGroup);

// --- Lighting Mood Presets ---
function applyLightingMood(mood) {
  scene.background = SKY_TEXTURES[mood] || SKY_TEXTURES.morning;

  if (mood === 'morning') {
    scene.fog = new THREE.FogExp2(0x8ea69e, 0.0085);
    scene.environmentIntensity = 0.58;
    renderer.toneMappingExposure = 1.08;
    hemiLight.color.setHex(0xd6ecff);
    hemiLight.groundColor.setHex(0x3a4d30);
    hemiLight.intensity = 0.85;
    sunLight.color.setHex(0xffe8bf);
    sunLight.intensity = 3.0;
    sunLight.position.set(22, 16, 16);
  } else if (mood === 'day') {
    scene.fog = new THREE.FogExp2(0x9bc0de, 0.0055);
    scene.environmentIntensity = 0.72;
    renderer.toneMappingExposure = 1.04;
    hemiLight.color.setHex(0xe2f2ff);
    hemiLight.groundColor.setHex(0x425236);
    hemiLight.intensity = 0.95;
    sunLight.color.setHex(0xfffcf2);
    sunLight.intensity = 2.7;
    sunLight.position.set(16, 28, 14);
  } else {
    scene.fog = new THREE.FogExp2(0x52424a, 0.009);
    scene.environmentIntensity = 0.44;
    renderer.toneMappingExposure = 1.12;
    hemiLight.color.setHex(0xb8a4d4);
    hemiLight.groundColor.setHex(0x382820);
    hemiLight.intensity = 0.62;
    sunLight.color.setHex(0xffb878);
    sunLight.intensity = 3.3;
    sunLight.position.set(26, 11, 14);
  }

  moodButtonsEl.querySelectorAll('.mood-btn').forEach((btn) => {
    btn.classList.toggle('active', btn.dataset.mood === mood);
  });
}

// --- Load Blender-Authored High-Detail GLB Assets ---
const gltfLoader = new GLTFLoader();
const loadedGroups = new Map();
let activeDef = NATURE_DEFINITIONS[0];
let activeGroup = null;
let isWireframe = false;

function applyWireframe(group, enabled) {
  if (!group) return;
  group.traverse((obj) => {
    if (!obj.isMesh) return;
    const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
    mats.forEach((m) => {
      if (m) m.wireframe = enabled;
    });
  });
}

function updateInfoPanel(def, group) {
  group.updateMatrixWorld(true);
  const box = new THREE.Box3().setFromObject(group);
  const size = new THREE.Vector3();
  box.getSize(size);

  let meshCount = 0;
  let triCount = 0;
  group.traverse((obj) => {
    if (obj.isMesh && obj.geometry) {
      meshCount += 1;
      const geo = obj.geometry;
      triCount += geo.index ? geo.index.count / 3 : geo.attributes.position.count / 3;
    }
  });

  infoTitle.textContent = `${def.label}（Blender 4.0 製）`;
  infoOrigin.textContent = def.originNote;
  infoSize.textContent = `${size.x.toFixed(1)} × ${size.y.toFixed(1)} × ${size.z.toFixed(1)} m`;
  infoStats.textContent = `${meshCount} meshes / ${Math.round(triCount).toLocaleString()} tris`;
  infoUsage.textContent = def.usageHint;
}

async function loadBlenderPart(def) {
  if (loadedGroups.has(def.id)) {
    return loadedGroups.get(def.id);
  }
  const url = `./models/${def.fileName}`;
  const gltf = await gltfLoader.loadAsync(url);
  const group = gltf.scene;
  group.traverse((obj) => {
    if (obj.isMesh) {
      obj.castShadow = true;
      obj.receiveShadow = true;
      const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
      mats.forEach((m) => {
        if (m) {
          m.side = THREE.DoubleSide;
          if (m.alphaTest > 0 || m.transparent) {
            m.alphaTest = 0.42;
            m.transparent = false;
          }
        }
      });
    }
  });
  group.visible = false;
  scene.add(group);
  loadedGroups.set(def.id, group);
  return group;
}

async function selectPart(partId) {
  const def = NATURE_DEFINITIONS.find((p) => p.id === partId);
  if (!def) return;

  activeDef = def;
  partButtonsEl.querySelectorAll('.part-btn').forEach((btn) => {
    btn.classList.toggle('active', btn.dataset.partId === def.id);
  });

  exportStatus.textContent = 'Blender GLB を読み込み中...';
  try {
    const group = await loadBlenderPart(def);
    if (activeGroup) activeGroup.visible = false;
    activeGroup = group;
    activeGroup.visible = true;
    applyWireframe(activeGroup, isWireframe);

    camera.position.set(...def.cameraPos);
    controls.target.set(...def.cameraTarget);
    controls.update();

    updateInfoPanel(def, activeGroup);
    exportStatus.textContent = '';
  } catch (err) {
    console.error('Failed to load Blender GLB:', err);
    exportStatus.textContent = 'エラー: GLB読み込みに失敗しました';
  }
}

NATURE_DEFINITIONS.forEach((def) => {
  const btn = document.createElement('button');
  btn.type = 'button';
  btn.className = 'part-btn';
  btn.dataset.partId = def.id;
  btn.textContent = def.label;
  btn.addEventListener('click', () => selectPart(def.id));
  partButtonsEl.appendChild(btn);
});

moodButtonsEl.querySelectorAll('.mood-btn').forEach((btn) => {
  btn.addEventListener('click', () => applyLightingMood(btn.dataset.mood));
});

wireframeToggle.addEventListener('change', () => {
  isWireframe = wireframeToggle.checked;
  loadedGroups.forEach((g) => applyWireframe(g, isWireframe));
});

helpersToggle.addEventListener('change', () => {
  helpersGroup.visible = helpersToggle.checked;
});

// Direct download of the Blender-exported .glb file
exportBtn.addEventListener('click', () => {
  if (!activeDef) return;
  const link = document.createElement('a');
  link.href = `./models/${activeDef.fileName}`;
  link.download = activeDef.fileName;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  exportStatus.textContent = `ダウンロード開始: ${activeDef.fileName}`;
});

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

// --- Init ---
applyLightingMood('morning');
selectPart('natureDiorama');

function animate() {
  requestAnimationFrame(animate);
  controls.update();
  renderer.render(scene, camera);
}
animate();
