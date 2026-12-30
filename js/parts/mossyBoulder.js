import * as THREE from 'three';
import { createOrganicBlob } from '../organicGeo.js';

/**
 * 5. 苔むした岩・巨石群（MossyBoulder）
 * Origin (0, 0, 0): Ground center of boulder cluster.
 * Approximate size: 3.4m (W) x 2.1m (H) x 2.9m (D)
 */
export function createMossyBoulder(materials) {
  const group = new THREE.Group();
  group.name = 'MossyBoulder';

  // 4 interlocking angular sculpted granite boulders
  const rocks = [
    { pos: [-0.25, 0.78, -0.1], r: 1.15, scale: [1.18, 0.86, 1.02], rot: [0.15, 0.4, 0.1], seed: 31.2, moss: true },
    { pos: [0.95, 0.52, 0.35], r: 0.78, scale: [1.12, 0.76, 0.95], rot: [-0.2, 1.2, 0.15], seed: 32.7, moss: true },
    { pos: [-1.05, 0.38, 0.58], r: 0.62, scale: [1.15, 0.72, 1.05], rot: [0.1, 2.1, -0.15], seed: 33.9, moss: true },
    { pos: [0.22, 0.32, 0.88], r: 0.48, scale: [1.2, 0.68, 0.9], rot: [0.05, 0.8, 0.2], seed: 34.5, moss: false },
  ];

  rocks.forEach((rk, idx) => {
    const rockGeo = createOrganicBlob(rk.r, 2, rk.seed, 0.26, rk.scale);
    const rock = new THREE.Mesh(rockGeo, materials.graniteRock);
    rock.position.set(...rk.pos);
    rock.rotation.set(...rk.rot);
    rock.name = `Boulder_Rock_${idx + 1}`;
    rock.castShadow = true;
    rock.receiveShadow = true;
    group.add(rock);

    // Lush velvety green forest moss cap nestled on top of the boulder
    if (rk.moss) {
      const mossGeo = createOrganicBlob(rk.r * 0.72, 2, rk.seed + 5.5, 0.22, [rk.scale[0] * 1.02, 0.28, rk.scale[2] * 0.96]);
      const mossCap = new THREE.Mesh(mossGeo, materials.forestMoss);
      mossCap.position.set(rk.pos[0], rk.pos[1] + rk.r * rk.scale[1] * 0.72, rk.pos[2]);
      mossCap.rotation.y = rk.rot[1];
      mossCap.name = `Boulder_MossCap_${idx + 1}`;
      mossCap.castShadow = true;
      mossCap.receiveShadow = true;
      group.add(mossCap);
    }
  });

  // Small wild fern / grass tufts growing in rock crevices
  const bladeGeo = new THREE.ConeGeometry(0.045, 0.45, 4);
  bladeGeo.translate(0, 0.225, 0);
  const tuftAnchors = [
    [0.42, 0.02, 0.55],
    [-0.78, 0.02, -0.52],
    [0.82, 0.02, -0.45],
  ];
  tuftAnchors.forEach(([tx, ty, tz], tIdx) => {
    for (let b = 0; b < 6; b++) {
      const a = (b / 6) * Math.PI * 2 + tIdx;
      const blade = new THREE.Mesh(bladeGeo, materials.grassBlade);
      blade.position.set(tx + Math.cos(a) * 0.06, ty, tz + Math.sin(a) * 0.06);
      blade.rotation.set(Math.sin(a) * 0.45, a, Math.cos(a) * 0.45);
      blade.name = `Boulder_GrassBlade_${tIdx + 1}_${b + 1}`;
      blade.castShadow = true;
      group.add(blade);
    }
  });

  return group;
}
