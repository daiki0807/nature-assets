import * as THREE from 'three';
import { createBroadleafTree } from './broadleafTree.js';
import { createCedarTree } from './cedarTree.js';
import { createSakuraTree } from './sakuraTree.js';
import { createBambooGrove } from './bambooGrove.js';
import { createMossyBoulder } from './mossyBoulder.js';
import { createHydrangeaBush } from './hydrangeaBush.js';

/**
 * Composes all 6 nature assets into a harmonious forest clearing diorama to inspect relative scale.
 */
function createNatureDiorama(materials) {
  const group = new THREE.Group();
  group.name = 'NatureForestPack6';

  const placements = [
    { build: createCedarTree, x: -9.5, z: -1.5 },
    { build: createBroadleafTree, x: -3.5, z: -0.5 },
    { build: createSakuraTree, x: 3.5, z: -0.2 },
    { build: createBambooGrove, x: 9.2, z: -1.0 },
    { build: createMossyBoulder, x: -1.2, z: 3.6 },
    { build: createHydrangeaBush, x: 3.2, z: 3.8 },
  ];

  placements.forEach(({ build, x, z }) => {
    const item = build(materials);
    item.position.set(x, 0, z);
    group.add(item);
  });

  return group;
}

export const NATURE_DEFINITIONS = [
  {
    id: 'broadleafTree',
    label: 'クスノキ・広葉樹',
    subtitle: 'Broadleaf Tree',
    fileName: 'nature_broadleaf_tree.glb',
    originNote: '幹の根元中心 (0, 0, 0)',
    usageHint: '公園・街路樹・森のシンボルツリー向け',
    cameraPos: [8.5, 6.2, 11.5],
    cameraTarget: [0, 4.0, 0],
    build: createBroadleafTree,
  },
  {
    id: 'cedarTree',
    label: '日本の杉（針葉樹）',
    subtitle: 'Japanese Cedar / Sugi',
    fileName: 'nature_cedar_tree.glb',
    originNote: '幹の根元中心 (0, 0, 0)',
    usageHint: '神社境内・山林・背景の並木向け',
    cameraPos: [8.5, 7.2, 12.5],
    cameraTarget: [0, 5.2, 0],
    build: createCedarTree,
  },
  {
    id: 'sakuraTree',
    label: '満開の桜',
    subtitle: 'Cherry Blossom / Sakura',
    fileName: 'nature_sakura_tree.glb',
    originNote: '幹の根元中心 (0, 0, 0)',
    usageHint: '川沿い・公園・学校・春の街並み向け',
    cameraPos: [8.0, 5.2, 10.5],
    cameraTarget: [0, 3.4, 0],
    build: createSakuraTree,
  },
  {
    id: 'bambooGrove',
    label: '竹林クラスター',
    subtitle: 'Bamboo Grove (7 Culms)',
    fileName: 'nature_bamboo_grove.glb',
    originNote: '株の中心底面 (0, 0, 0)',
    usageHint: '和風庭園・神社裏・小道の背景向け',
    cameraPos: [6.2, 5.2, 8.8],
    cameraTarget: [0, 3.6, 0],
    build: createBambooGrove,
  },
  {
    id: 'mossyBoulder',
    label: '苔むした巨石群',
    subtitle: 'Mossy Granite Boulders',
    fileName: 'nature_mossy_boulder.glb',
    originNote: '岩群の底面中心 (0, 0, 0)',
    usageHint: '公園・渓流・庭園・山道プロップ向け',
    cameraPos: [4.2, 2.8, 5.2],
    cameraTarget: [0, 0.9, 0],
    build: createMossyBoulder,
  },
  {
    id: 'hydrangeaBush',
    label: '紫陽花と草むら',
    subtitle: 'Hydrangea Shrub & Grass',
    fileName: 'nature_hydrangea_bush.glb',
    originNote: '株の底面中心 (0, 0, 0)',
    usageHint: '歩道植え込み・寺社・住宅前花壇向け',
    cameraPos: [3.2, 2.1, 3.8],
    cameraTarget: [0, 0.7, 0],
    build: createHydrangeaBush,
  },
  {
    id: 'natureDiorama',
    label: '森の6種並べ',
    subtitle: 'Nature Pack Lineup (6 Assets)',
    fileName: 'nature_forest_pack_6.glb',
    originNote: '中央底面 (0, 0, 0)',
    usageHint: '全6種のスケール比・色彩バランス確認用',
    cameraPos: [14, 9.5, 22],
    cameraTarget: [0, 3.8, 0.5],
    build: createNatureDiorama,
  },
];
