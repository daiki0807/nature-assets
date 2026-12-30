import * as THREE from 'three';
import { createOrganicBlob, createTaperedBranch } from '../organicGeo.js';

/**
 * 4. 竹林クラスター（BambooGrove / 日本の竹）
 * Origin (0, 0, 0): Ground center of bamboo cluster.
 * Approximate size: 2.9m (W) x 7.6m (H) x 2.9m (D)
 */
export function createBambooGrove(materials) {
  const group = new THREE.Group();
  group.name = 'BambooGrove';

  const stalks = [
    { x: 0.0, z: 0.0, h: 7.4, r: 0.068, leanX: 0.28, leanZ: 0.14 },
    { x: 0.52, z: 0.28, h: 6.7, r: 0.058, leanX: 0.42, leanZ: 0.25 },
    { x: -0.48, z: 0.36, h: 7.1, r: 0.062, leanX: -0.35, leanZ: 0.22 },
    { x: 0.22, z: -0.52, h: 6.2, r: 0.054, leanX: 0.18, leanZ: -0.38 },
    { x: -0.56, z: -0.42, h: 6.9, r: 0.06, leanX: -0.32, leanZ: -0.3 },
    { x: 0.78, z: -0.22, h: 5.5, r: 0.048, leanX: 0.48, leanZ: -0.18 },
    { x: -0.15, z: 0.75, h: 5.8, r: 0.05, leanX: -0.15, leanZ: 0.42 },
  ];

  stalks.forEach((st, sIdx) => {
    const stalkGroup = new THREE.Group();
    stalkGroup.name = `Bamboo_Stalk_${sIdx + 1}`;

    // Gently arching bamboo culm
    const pts = [
      new THREE.Vector3(st.x, 0, st.z),
      new THREE.Vector3(st.x + st.leanX * 0.15, st.h * 0.35, st.z + st.leanZ * 0.15),
      new THREE.Vector3(st.x + st.leanX * 0.52, st.h * 0.7, st.z + st.leanZ * 0.52),
      new THREE.Vector3(st.x + st.leanX, st.h, st.z + st.leanZ),
    ];
    const curve = new THREE.CatmullRomCurve3(pts);
    const culm = new THREE.Mesh(createTaperedBranch(pts, st.r, st.r * 0.42, 10, 16), materials.bambooCulm);
    culm.name = `Bamboo_Culm_${sIdx + 1}`;
    culm.castShadow = true;
    culm.receiveShadow = true;
    stalkGroup.add(culm);

    // Characteristic protruding bamboo nodal rings (節 / fushi)
    const nodeCount = Math.floor(st.h / 0.62);
    for (let n = 1; n <= nodeCount; n++) {
      const t = n / (nodeCount + 1);
      const p = curve.getPointAt(t);
      const rAtT = THREE.MathUtils.lerp(st.r, st.r * 0.42, Math.pow(t, 0.85));
      const ring = new THREE.Mesh(new THREE.TorusGeometry(rAtT * 1.06, 0.008, 6, 12), materials.bambooNode);
      ring.rotation.x = Math.PI / 2;
      ring.position.copy(p);
      ring.name = `Bamboo_Node_${sIdx + 1}_${n}`;
      stalkGroup.add(ring);

      // Delicate leaf sprays in upper 45% of each bamboo culm
      if (t > 0.52) {
        const angle = sIdx * 1.7 + n * 2.1;
        const leafOffset = new THREE.Vector3(Math.cos(angle) * 0.42, 0.12, Math.sin(angle) * 0.42);
        const leafBlob = new THREE.Mesh(
          createOrganicBlob(0.42, 1, sIdx * 3.1 + n, 0.25, [1.25, 0.42, 0.95]),
          materials.foliageBamboo
        );
        leafBlob.position.copy(p).add(leafOffset);
        leafBlob.rotation.y = angle;
        leafBlob.rotation.z = 0.22;
        leafBlob.name = `Bamboo_LeafTuft_${sIdx + 1}_${n}`;
        leafBlob.castShadow = true;
        leafBlob.receiveShadow = true;
        stalkGroup.add(leafBlob);
      }
    }

    group.add(stalkGroup);
  });

  return group;
}
