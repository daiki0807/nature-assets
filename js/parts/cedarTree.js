import * as THREE from 'three';
import { createTaperedBranch } from '../organicGeo.js';

/**
 * Creates a scalloped, organically drooping evergreen conifer foliage tier.
 */
function createConiferTierGeometry(radius, height, seed) {
  const geo = new THREE.ConeGeometry(radius, height, 18, 4, false);
  const pos = geo.attributes.position;
  const v = new THREE.Vector3();

  for (let i = 0; i < pos.count; i++) {
    v.fromBufferAttribute(pos, i);
    const angle = Math.atan2(v.z, v.x);
    const hNorm = (v.y + height / 2) / height; // 0 (bottom rim) -> 1 (tip)
    const rimFactor = Math.max(0, 1.0 - hNorm);

    // Scalloped bough lobes around circumference + natural downward droop at rim
    const lobe = 1.0 + Math.sin(angle * 7 + seed) * 0.16 * rimFactor + Math.cos(angle * 11 - seed) * 0.08 * rimFactor;
    const droop = -Math.pow(rimFactor, 1.5) * 0.28 * (0.6 + 0.4 * Math.sin(angle * 7 + seed));

    pos.setXYZ(i, v.x * lobe, v.y + droop, v.z * lobe);
  }

  geo.computeVertexNormals();
  return geo;
}

/**
 * 2. 日本の杉・針葉樹（CedarTree / 杉）
 * Origin (0, 0, 0): Ground center of trunk base.
 * Approximate size: 4.4m (W) x 11.2m (H) x 4.4m (D)
 */
export function createCedarTree(materials) {
  const group = new THREE.Group();
  group.name = 'CedarTree';

  // Straight tall Japanese cedar trunk (Sugi)
  const trunkPts = [
    new THREE.Vector3(0, 0, 0),
    new THREE.Vector3(0.03, 3.2, -0.02),
    new THREE.Vector3(-0.02, 6.8, 0.03),
    new THREE.Vector3(0, 10.2, 0),
  ];
  const trunk = new THREE.Mesh(createTaperedBranch(trunkPts, 0.34, 0.06, 12, 14), materials.barkCedar);
  trunk.name = 'Cedar_Trunk';
  trunk.castShadow = true;
  trunk.receiveShadow = true;
  group.add(trunk);

  // 7 layered evergreen needle tiers tapering gracefully to the crown spire
  const tiers = [
    { y: 3.1, r: 2.15, h: 2.35, seed: 1.0 },
    { y: 4.4, r: 1.92, h: 2.25, seed: 2.2 },
    { y: 5.7, r: 1.68, h: 2.15, seed: 3.5 },
    { y: 7.0, r: 1.42, h: 2.05, seed: 4.8 },
    { y: 8.2, r: 1.15, h: 1.90, seed: 6.1 },
    { y: 9.3, r: 0.85, h: 1.75, seed: 7.4 },
    { y: 10.35, r: 0.52, h: 1.65, seed: 8.7 },
  ];

  tiers.forEach((t, idx) => {
    const mesh = new THREE.Mesh(createConiferTierGeometry(t.r, t.h, t.seed), materials.foliageCedar);
    mesh.position.set(0, t.y, 0);
    mesh.rotation.y = idx * 0.65;
    mesh.name = `Cedar_Tier_${idx + 1}`;
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    group.add(mesh);
  });

  return group;
}
