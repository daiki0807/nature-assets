import * as THREE from 'three';
import { createOrganicBlob, createTaperedBranch } from '../organicGeo.js';

/**
 * 1. クスノキ・広葉樹（BroadleafTree）
 * Origin (0, 0, 0): Ground center of trunk base.
 * Approximate size: 6.4m (W) x 8.2m (H) x 6.2m (D)
 */
export function createBroadleafTree(materials) {
  const group = new THREE.Group();
  group.name = 'BroadleafTree';

  // Curved sturdy main trunk with root flare
  const trunkPts = [
    new THREE.Vector3(0, 0, 0),
    new THREE.Vector3(0.08, 1.3, -0.05),
    new THREE.Vector3(-0.06, 2.7, 0.08),
    new THREE.Vector3(0.05, 4.1, 0.02),
  ];
  const trunk = new THREE.Mesh(createTaperedBranch(trunkPts, 0.44, 0.22, 12, 14), materials.barkBroadleaf);
  trunk.name = 'Broadleaf_Trunk';
  trunk.castShadow = true;
  trunk.receiveShadow = true;
  group.add(trunk);

  // Buttress roots gripping the ground
  for (let i = 0; i < 5; i++) {
    const a = (i / 5) * Math.PI * 2 + 0.3;
    const rootPts = [
      new THREE.Vector3(Math.cos(a) * 0.2, 0.65, Math.sin(a) * 0.2),
      new THREE.Vector3(Math.cos(a) * 0.55, 0.24, Math.sin(a) * 0.55),
      new THREE.Vector3(Math.cos(a) * 0.95, 0.02, Math.sin(a) * 0.95),
    ];
    const root = new THREE.Mesh(createTaperedBranch(rootPts, 0.16, 0.04, 7, 8), materials.barkBroadleaf);
    root.name = `Broadleaf_Root_${i + 1}`;
    root.castShadow = true;
    root.receiveShadow = true;
    group.add(root);
  }

  // 5 diverging primary limbs reaching into the canopy
  const limbSpecs = [
    { dir: [1.5, 5.4, 0.8], mid: [0.65, 4.2, 0.35] },
    { dir: [-1.6, 5.6, 0.9], mid: [-0.7, 4.3, 0.4] },
    { dir: [0.4, 6.2, -1.5], mid: [0.2, 4.7, -0.65] },
    { dir: [-1.2, 5.2, -1.3], mid: [-0.55, 4.1, -0.55] },
    { dir: [0.2, 6.8, 0.2], mid: [0.1, 5.2, 0.1] },
  ];

  limbSpecs.forEach((spec, idx) => {
    const pts = [
      new THREE.Vector3(0.02, 3.3 + (idx % 2) * 0.35, 0.02),
      new THREE.Vector3(...spec.mid),
      new THREE.Vector3(...spec.dir),
    ];
    const limb = new THREE.Mesh(createTaperedBranch(pts, 0.18, 0.06, 8, 10), materials.barkBroadleaf);
    limb.name = `Broadleaf_Limb_${idx + 1}`;
    limb.castShadow = true;
    limb.receiveShadow = true;
    group.add(limb);
  });

  // Layered multi-scale organic foliage crown clusters
  const crownSpecs = [
    { pos: [0.0, 6.7, 0.0], r: 1.85, scale: [1.15, 0.82, 1.15], seed: 1.1 },
    { pos: [1.55, 5.6, 0.85], r: 1.45, scale: [1.1, 0.78, 1.05], seed: 2.3 },
    { pos: [-1.65, 5.8, 0.95], r: 1.5, scale: [1.12, 0.8, 1.08], seed: 3.7 },
    { pos: [0.45, 6.0, -1.55], r: 1.55, scale: [1.08, 0.82, 1.12], seed: 4.9 },
    { pos: [-1.35, 5.3, -1.35], r: 1.38, scale: [1.1, 0.76, 1.05], seed: 5.5 },
    { pos: [1.75, 5.0, -0.75], r: 1.25, scale: [1.05, 0.75, 1.05], seed: 6.2 },
    { pos: [0.15, 5.2, 1.65], r: 1.35, scale: [1.12, 0.76, 1.0], seed: 7.4 },
    { pos: [-0.4, 7.3, -0.25], r: 1.25, scale: [1.05, 0.82, 1.05], seed: 8.8 },
    { pos: [0.85, 6.9, 0.5], r: 1.15, scale: [1.08, 0.8, 1.0], seed: 9.6 },
  ];

  crownSpecs.forEach((c, idx) => {
    const geo = createOrganicBlob(c.r, 2, c.seed, 0.22, c.scale);
    const mesh = new THREE.Mesh(geo, materials.foliageBroadleaf);
    mesh.position.set(...c.pos);
    mesh.name = `Broadleaf_Canopy_${idx + 1}`;
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    group.add(mesh);
  });

  return group;
}
