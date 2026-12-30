import * as THREE from 'three';

/**
 * Creates an organically displaced icosahedron (for natural foliage clouds, boulders, and moss).
 */
export function createOrganicBlob(radius, detail, seed, amp = 0.18, scaleVec = [1, 1, 1]) {
  const geo = new THREE.IcosahedronGeometry(radius, detail);
  const pos = geo.attributes.position;
  const v = new THREE.Vector3();

  for (let i = 0; i < pos.count; i++) {
    v.fromBufferAttribute(pos, i);
    const nx = v.x / radius;
    const ny = v.y / radius;
    const nz = v.z / radius;

    // Multi-frequency trigonometric organic displacement
    const n1 = Math.sin(nx * 3.1 + seed) * Math.cos(ny * 2.7 - seed * 0.7) * Math.sin(nz * 3.4 + seed * 1.3);
    const n2 = Math.sin(nx * 6.3 - nz * 5.1 + seed * 2.1) * 0.35;
    const disp = 1.0 + (n1 + n2) * amp;

    pos.setXYZ(i, v.x * disp * scaleVec[0], v.y * disp * scaleVec[1], v.z * disp * scaleVec[2]);
  }

  geo.computeVertexNormals();
  return geo;
}

/**
 * Creates a tapered, organically curved limb/trunk along an array of THREE.Vector3 control points.
 */
export function createTaperedBranch(points, rBottom, rTop, radialSegs = 10, tubularSegs = 14) {
  const curve = new THREE.CatmullRomCurve3(points);
  const geo = new THREE.TubeGeometry(curve, tubularSegs, 1.0, radialSegs, false);
  const pos = geo.attributes.position;
  const center = new THREE.Vector3();
  const vert = new THREE.Vector3();

  const ringCount = tubularSegs + 1;
  const vertsPerRing = radialSegs + 1;

  for (let i = 0; i < ringCount; i++) {
    const t = i / tubularSegs;
    curve.getPointAt(t, center);
    // Natural root flare near bottom + smooth taper toward tip
    const flare = t < 0.15 ? 1.0 + Math.pow(1.0 - t / 0.15, 2) * 0.35 : 1.0;
    const r = THREE.MathUtils.lerp(rBottom, rTop, Math.pow(t, 0.85)) * flare;

    for (let j = 0; j < vertsPerRing; j++) {
      const idx = i * vertsPerRing + j;
      vert.fromBufferAttribute(pos, idx);
      vert.sub(center).multiplyScalar(r).add(center);
      pos.setXYZ(idx, vert.x, vert.y, vert.z);
    }
  }

  geo.computeVertexNormals();
  return geo;
}
