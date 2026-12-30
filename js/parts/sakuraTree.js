import * as THREE from 'three';
import { createOrganicBlob, createTaperedBranch } from '../organicGeo.js';

/**
 * 3. 満開の桜の木（SakuraTree）
 * Origin (0, 0, 0): Ground center of trunk base.
 * Approximate size: 7.0m (W) x 6.8m (H) x 6.6m (D)
 */
export function createSakuraTree(materials) {
  const group = new THREE.Group();
  group.name = 'SakuraTree';

  // Gracefully leaning cherry tree trunk with lenticel-ringed bark
  const trunkPts = [
    new THREE.Vector3(0, 0, 0),
    new THREE.Vector3(0.14, 1.0, 0.08),
    new THREE.Vector3(0.22, 2.0, 0.05),
    new THREE.Vector3(0.08, 2.8, -0.05),
  ];
  const trunk = new THREE.Mesh(createTaperedBranch(trunkPts, 0.38, 0.22, 12, 12), materials.barkSakura);
  trunk.name = 'Sakura_Trunk';
  trunk.castShadow = true;
  trunk.receiveShadow = true;
  group.add(trunk);

  // Wide spreading crooked cherry boughs
  const boughs = [
    [new THREE.Vector3(0.12, 2.3, 0.02), new THREE.Vector3(1.25, 3.2, 0.7), new THREE.Vector3(2.35, 3.85, 1.15)],
    [new THREE.Vector3(0.1, 2.4, 0.0), new THREE.Vector3(-1.15, 3.3, 0.85), new THREE.Vector3(-2.25, 4.1, 1.35)],
    [new THREE.Vector3(0.08, 2.5, -0.04), new THREE.Vector3(-0.95, 3.6, -1.2), new THREE.Vector3(-1.9, 4.35, -1.85)],
    [new THREE.Vector3(0.1, 2.5, -0.02), new THREE.Vector3(1.15, 3.65, -1.1), new THREE.Vector3(2.05, 4.5, -1.65)],
    [new THREE.Vector3(0.08, 2.6, -0.04), new THREE.Vector3(0.05, 3.9, 0.1), new THREE.Vector3(-0.15, 5.1, 0.2)],
  ];

  boughs.forEach((pts, idx) => {
    const limb = new THREE.Mesh(createTaperedBranch(pts, 0.17, 0.05, 8, 10), materials.barkSakura);
    limb.name = `Sakura_Bough_${idx + 1}`;
    limb.castShadow = true;
    limb.receiveShadow = true;
    group.add(limb);
  });

  // Lush billowing pink sakura blossom clusters
  const blossoms = [
    { pos: [0.0, 5.4, 0.1], r: 1.7, scale: [1.3, 0.72, 1.25], seed: 10.1 },
    { pos: [2.1, 4.2, 1.05], r: 1.45, scale: [1.25, 0.68, 1.15], seed: 11.4 },
    { pos: [-2.1, 4.4, 1.2], r: 1.48, scale: [1.22, 0.7, 1.18], seed: 12.7 },
    { pos: [-1.75, 4.6, -1.65], r: 1.42, scale: [1.2, 0.7, 1.2], seed: 13.9 },
    { pos: [1.9, 4.7, -1.45], r: 1.45, scale: [1.22, 0.72, 1.15], seed: 14.5 },
    { pos: [0.25, 4.3, 1.85], r: 1.25, scale: [1.2, 0.66, 1.1], seed: 15.8 },
    { pos: [-0.25, 4.7, -1.85], r: 1.28, scale: [1.18, 0.68, 1.12], seed: 16.3 },
    { pos: [0.9, 5.7, -0.45], r: 1.15, scale: [1.15, 0.72, 1.15], seed: 17.6 },
    { pos: [-0.95, 5.6, 0.35], r: 1.18, scale: [1.15, 0.72, 1.15], seed: 18.2 },
  ];

  blossoms.forEach((b, idx) => {
    const mesh = new THREE.Mesh(createOrganicBlob(b.r, 2, b.seed, 0.2, b.scale), materials.foliageSakura);
    mesh.position.set(...b.pos);
    mesh.name = `Sakura_Blossom_${idx + 1}`;
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    group.add(mesh);
  });

  // Subtle fallen sakura petals scattered around the roots on the ground
  const petalGeo = new THREE.CircleGeometry(0.06, 5);
  petalGeo.rotateX(-Math.PI / 2);
  for (let i = 0; i < 24; i++) {
    const a = i * 2.39996;
    const dist = 0.55 + ((i * 37) % 100) / 100 * 1.9;
    const petal = new THREE.Mesh(petalGeo, materials.foliageSakura);
    petal.position.set(Math.cos(a) * dist, 0.015, Math.sin(a) * dist);
    petal.rotation.y = a;
    petal.name = `Sakura_FallenPetal_${i + 1}`;
    group.add(petal);
  }

  return group;
}
