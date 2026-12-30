import * as THREE from 'three';
import { createOrganicBlob } from '../organicGeo.js';

/**
 * 6. 紫陽花と草むら（HydrangeaBush / 低木・花壇）
 * Origin (0, 0, 0): Ground center of bush mound.
 * Approximate size: 2.3m (W) x 1.45m (H) x 2.1m (D)
 */
export function createHydrangeaBush(materials) {
  const group = new THREE.Group();
  group.name = 'HydrangeaBush';

  // Organic mossy soil mound base
  const mound = new THREE.Mesh(createOrganicBlob(0.95, 2, 41.0, 0.14, [1.15, 0.24, 1.05]), materials.soilMound);
  mound.position.set(0, 0.08, 0);
  mound.name = 'Bush_SoilMound';
  mound.receiveShadow = true;
  group.add(mound);

  // Layered dark-green shrub foliage clusters
  const bushClusters = [
    { pos: [0.0, 0.56, 0.0], r: 0.72, scale: [1.18, 0.85, 1.12], seed: 42.1 },
    { pos: [0.58, 0.46, 0.28], r: 0.54, scale: [1.1, 0.82, 1.05], seed: 43.3 },
    { pos: [-0.56, 0.48, 0.24], r: 0.56, scale: [1.12, 0.82, 1.08], seed: 44.5 },
    { pos: [0.15, 0.48, -0.52], r: 0.55, scale: [1.15, 0.8, 1.02], seed: 45.7 },
    { pos: [-0.32, 0.42, -0.45], r: 0.48, scale: [1.08, 0.8, 1.08], seed: 46.9 },
  ];

  bushClusters.forEach((c, idx) => {
    const mesh = new THREE.Mesh(createOrganicBlob(c.r, 2, c.seed, 0.24, c.scale), materials.foliageBroadleaf);
    mesh.position.set(...c.pos);
    mesh.name = `Bush_Foliage_${idx + 1}`;
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    group.add(mesh);
  });

  // Clustered blue & lavender-violet Hydrangea flower heads (紫陽花の花房)
  const flowers = [
    { pos: [0.08, 1.15, 0.14], r: 0.23, violet: false, seed: 51 },
    { pos: [-0.45, 0.96, 0.42], r: 0.21, violet: true, seed: 52 },
    { pos: [0.55, 0.92, 0.45], r: 0.20, violet: false, seed: 53 },
    { pos: [-0.22, 1.06, -0.36], r: 0.22, violet: true, seed: 54 },
    { pos: [0.46, 0.98, -0.32], r: 0.19, violet: false, seed: 55 },
    { pos: [-0.72, 0.72, 0.08], r: 0.18, violet: false, seed: 56 },
    { pos: [0.82, 0.68, 0.02], r: 0.18, violet: true, seed: 57 },
    { pos: [0.12, 0.82, 0.68], r: 0.19, violet: true, seed: 58 },
  ];

  flowers.forEach((fl, idx) => {
    const mat = fl.violet ? materials.hydrangeaViolet : materials.hydrangeaBlue;
    const head = new THREE.Mesh(createOrganicBlob(fl.r, 2, fl.seed, 0.16, [1.05, 0.92, 1.05]), mat);
    head.position.set(...fl.pos);
    head.name = `Bush_HydrangeaBloom_${idx + 1}`;
    head.castShadow = true;
    head.receiveShadow = true;
    group.add(head);
  });

  // Wild grass blades framing the perimeter of the shrub
  const bladeGeo = new THREE.ConeGeometry(0.038, 0.42, 4);
  bladeGeo.translate(0, 0.21, 0);
  for (let i = 0; i < 20; i++) {
    const a = (i / 20) * Math.PI * 2;
    const dist = 0.82 + (i % 3) * 0.14;
    const blade = new THREE.Mesh(bladeGeo, materials.grassBlade);
    blade.position.set(Math.cos(a) * dist, 0.02, Math.sin(a) * dist);
    blade.rotation.set(Math.sin(a) * 0.42, a, Math.cos(a) * 0.42);
    blade.name = `Bush_GrassBlade_${i + 1}`;
    blade.castShadow = true;
    group.add(blade);
  }

  return group;
}
