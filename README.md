# nature-assets

Blender 4.0（`bpy` / `bmesh` / Principled BSDF）で制作した日本の自然・樹木3Dアセット6種（`.glb` / `.blend`）と、Three.js リアルタイムプレビュー＆ダウンロード用 Web アプリです。

512×512 のアルファ抜き植物テクスチャ（葉脈・5弁の切れ込み入り桜花房・羽毛状杉針葉・竹葉ファン・4弁紫陽花小花）と法線マップを `.glb` に完全同梱しているため、Unity / Blender / Three.js へそのまま持ち込んで使えます。

## 収録アセット（`1 unit = 1 m` / 底面中心原点）

| 自然アセット | `.glb` ファイル | サイズ | 主な特徴 |
| :--- | :--- | :--- | :--- |
| **1. クスノキ・広葉樹** | `models/nature_broadleaf_tree.glb` | `478 KB` | 板根・多段分岐枝・葉脈＆法線マップ付き7枚葉小枝カード |
| **2. 日本の杉（針葉樹）** | `models/nature_cedar_tree.glb` | `667 KB` | 繊維質樹皮・14段の枝輪生・羽毛状針葉スプレー |
| **3. 満開の桜** | `models/nature_sakura_tree.glb` | `458 KB` | 桜樹皮・広がる枝ぶり・切れ込み＆雄しべ付き5弁花房＋散り花びら |
| **4. 竹林クラスター** | `models/nature_bamboo_grove.glb` | `275 KB` | 艶のある青竹8本（節リング付き）・細長い笹葉7枚ファン |
| **5. 苔むした巨石群** | `models/nature_mossy_boulder.glb` | `231 KB` | 多層ノイズ変位花崗岩・滑らかな頂点法線苔ブレンド・隙間のシダ |
| **6. 紫陽花と草むら** | `models/nature_hydrangea_bush.glb` | `267 KB` | 放射状の木質茎・濃緑葉・青/紫の4弁小花ブーケ |
| **全6種セット** | `models/nature_forest_pack_6.glb` | `2.1 MB` | 6種すべてを配置した森ジオラマパック |

## Blender 原データ・再生成スクリプト
- `blender/nature_assets_pack.blend` — Blender 4.0 プロジェクトファイル（テクスチャパック済み）
- `blender/generate_botanical_textures.py` — 512×512 アルファ抜き植物テクスチャ＆Sobel法線マップ生成スクリプト
- `blender/build_nature_assets.py` — 6種モデル生成・`.glb`書き出し・Cyclesレンダリングスクリプト
- `blender/nature_cycles_showcase.png` / `nature_cycles_closeup.png` — Cycles レンダリング画像

## ローカル起動方法

```bash
python3 -m http.server 8080
# または
npx serve .
```
