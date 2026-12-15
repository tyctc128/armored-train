# 鋼軌堡壘

九四式裝甲列車模擬遊戲（網頁 3D，Three.js）。玩家獨自一人操作整列裝甲列車，在車廂間奔走，輪流擔任指揮官、主砲手、機槍手。

線上試玩：https://tyctc128.github.io/armored-train/

設計文件：[docs/GDD.md](docs/GDD.md)

## 執行

```bash
npm install
npm run dev
```

開啟 http://localhost:5173 ，按「開始」後點擊畫面鎖定滑鼠。按 **H** 查看操作說明。

## 目前進度：M1 原型

- 3.2 km 鐵道與 16 km 見方地形、樹林、村落、起點站
- 九四式 8 節編成：警戒車、火砲車甲乙丙、指揮車、機關車、炭水車、電源車
- 指揮車傳令鐘（約 2 秒傳令延遲）控制司機調速，終點自動減速
- 3D 角色在車內走動、經艙口上車頂、沿機關車腳踏板通過（暴露位置提示）
- 十四年式十糎高射砲：依史料最大射程校正的外彈道、自動產生的射表、表尺（密位）直接瞄準具、25 秒裝填
- 九二式重機関銃 11 處：每分 450 發、30 發保彈板、槍管過熱
- 火砲車乙車頂雙像測距儀與指揮台觀測鏡（目測）→ 目標簿
- 火砲車丙前後兩座密閉砲塔（八八式七糎砲），同一崗位指揮兩座連動、輪流射擊
- 試驗靶場：靶板、土嚢陣地、移動靶車
- 第三人稱列車鏡頭；3D 定位錄音音效（依音速延遲、遠距離高頻衰減）、隨速度變化的輪軌聲、發車汽笛、停車怠速聲、騎兵馬蹄聲
- 第一關「試驗運行」教學：7 章、57 個步驟，逐步提示按鍵、導引前往位置並自動判定完成（`src/tutorial/steps.js`）
- 右下角列車簡圖、數字鍵 1–8 自動走到車廂、車廂圖鑑（I）
- 第二關「沿線巡邏」：AI 軍士、敵騎兵與步兵、穿甲損傷、預備士兵
- 第三關「斷軌」：敵工兵炸斷鐵軌、司機 150 m 內才看得到斷口（太快會出軌）、下車在敵火下修軌（`src/world/railBreak.js`）
- 第四關「山谷伏擊」：稜線後的敵迫砲陣地逐發試射；電源車九七式曲射歩兵砲（曲射射表）依觀測哨回報修正彈著（`src/enemy/battery.js`）
- 第五關「鋼鐵對決」：敵裝甲列車（4 節）沿同一條鐵道駛來對峙砲戰；分車耐久與穿甲、砲手對敵車自動改用尖鋭弾（`src/enemy/enemyTrain.js`）

## 寫實視覺

畫面以「上了色的老照片」為目標，時空設定在昭和九年十二月的滿洲平原（考據與素材出處見 `docs/references.md`）。

- **光照**：實拍的冬季全景 HDR 當天空與環境光，太陽仰角約 20°；地平線在著色器裡混入薄霧（`src/world/environment.js`）
- **材質**：模型的平塗材質在載入時換成帶法線／粗糙度細節的 PBR 材質，並依高度加上揚塵、煤煙、雨痕、掉漆（`src/render/materials.js`）
- **縫隙陰影**：每節車廂用 Blender 烘焙一張 AO 貼圖（`public/models/*_ao.jpg`，第二組 UV）；軍士與馬烘焙到頂點色
- **車內電燈**：少數幾盞點光源，每幀移到離鏡頭最近的燈泡上（`src/render/interiorLights.js`）
- **後製**：柔和光暈、色調調整、輕微暗角（`src/render/post.js`）
- **人物**：MPFB（MakeHuman）產生的人體做成軍服並綁到簡化骨架，沿用原本的程式姿勢（`tools/blender/soldier.py`）；車外作戰的步兵與敵軍穿外套、戴防寒帽，外套下襬會跟著雙腿擺動。軍服是從胸口、肩胛往下垂掛的寬鬆剪裁並帶縐褶；臉部用 MakeHuman 的表情單元做出各兵種不同的神情；眼球放在由網格量出的眼眶位置；走路時骨盆隨步伐下沉，踩地的腳貼著地面
- **地景**：枯草／泥土／殘雪混合的地表、落葉後的楊樹與柳樹、枯草叢（影片中當天沒有積雪，所以平地不鋪雪）、紅磚站房、水塔、號誌機、土坯民房（`src/world/`）
- **特效**：火球轉黑煙、碎屑、硝煙、煤煙與蒸汽，會隨風飄散（`src/weapons/effects.js`）
- **畫質**：暫停畫面可切換「高／低」；預設依顯示卡自動選擇（內建顯示卡用「低」：關後製、解析度與陰影減半、樹與草減量、貼圖邊長減半）。貼圖大小在載入時決定，切換後要重新整理頁面才會套用

貼圖素材放在 `assets/pbr/`（Poly Haven 原檔），由 `python tools/textures/pack.py` 壓縮到 `public/textures/`。

## Blender 模型

8 節車廂模型都由 `tools/blender/` 的 Python 腳本驅動 Blender 產生；共用零件（車體、車內結構、內裝、底架、機槍、機槍塔、窗）在 `parts.py`。
外觀與內裝依《世界裝甲列車圖解百科》的照片還原（分段加高的車體、多面體砲塔、車頂機槍塔、1934 年式細條紋迷彩），各腳本開頭有對應的照片說明。

| 車廂 | 腳本 |
|---|---|
| 警戒車 | `guard_car.py` |
| 火砲車甲／乙 | `gun_car.py -- A`／`gun_car.py -- B` |
| 火砲車丙 | `gun_car_c.py` |
| 指揮車 | `command_car.py` |
| 機關車 | `locomotive.py` |
| 炭水車 | `tender_car.py` |
| 電源車 | `power_car.py` |

```bash
powershell -File tools/blender/build_all.ps1
# 或單節（Linux／macOS）：
blender -b --factory-startup -P tools/blender/gun_car.py -- B
# 車廂重建後，把烘焙的 AO 貼圖壓成灰階：
python tools/textures/shrink_ao.py
# 軍士（需先在 Blender 安裝 MPFB 外掛；不要加 --factory-startup）與戰馬：
python tools/textures/skin.py                        # 皮膚貼圖調色（軍士模型會讀取）
- 車身迷彩與車內牆面是程式畫的整張貼圖（`public/textures/camo_d.jpg`、`interior_d.jpg`），遊戲載入後套在模型原本的 UV 上；重畫請執行 `python tools/textures/camo.py`、`python tools/textures/interior.py`（新增 public 下的檔案後要重啟開發伺服器）
blender -b -P tools/blender/soldier.py -- soldier   # 另有 crew、officer、enemy
blender -b --factory-startup -P tools/blender/horse.py
```

加參數 `interior` 只渲染車內檢查圖（不輸出模型），輸出到環境變數 `MODEL_SCRATCH` 指定的資料夾。

每節會產生：
- `public/models/<名稱>.glb`：遊戲載入（Draco 壓縮，解碼器在 `public/draco/`）
- `assets/blender/<名稱>.blend`：可用 Blender 開啟檢視、修改
- `docs/preview/<名稱>.png`：預覽圖

注意：
- 手動修改 .blend 後，請自行匯出成同名 .glb；重新執行腳本會覆蓋手動修改。
- 節點名稱（Turret、Elev、Muzzle、Sight、MG_*、RF_Yaw、ConsoleAnchor、Chimney、Wheelset_* 等）遊戲會用到，請勿更名；缺節點的模型會自動退回程式建模。
- 車廂尺寸須與 `src/train/carModels.js` 的程式建模一致（走動範圍、崗位位置都依它判定）。
- 開發伺服器不監看 `public/models`（避免 Blender 寫檔時中斷），新增模型檔後要重新啟動 `npm run dev`。

## 音效

`public/sfx/` 的音效取自[効果音ラボ](https://soundeffect-lab.info/)（裁切、調整音量後使用）。依該站規約可免費、免標示用於遊戲內，
但**不得把音效檔單獨再散布或另作素材發布**；修改來源或裁切方式見 `src/audio.js` 的 `SAMPLES` 對照表。錄音載入前（或載入失敗）會退回程式合成音。

蒸汽機關車的排汽聲（`chuff_*.mp3`）與怠速聲（`idle.mp3`）另取自 Freesound 的實錄，皆為 CC0：

- 排汽聲：keithpeter「steam-train-leaving-moor-st-station」<https://freesound.org/people/keithpeter/sounds/125211/>（英國 Hall 級機關車起步，裁成一聲一聲）
- 怠速聲：relwin「d_s480_idle」<https://freesound.org/people/relwin/sounds/686062/>（Durango & Silverton 480 號）

裁切方式見 `tools/audio/cut_steam.py`（用 Blender 內建的 aud 模組，不需另裝 ffmpeg）。這兩段不是九四式裝甲列車所用機關車的錄音，只是同為蒸汽機關車的聲音。

## 目錄

| 路徑 | 內容 |
|---|---|
| `src/world/` | 地形、鐵道、場景、天空 |
| `src/train/` | 車廂模型、列車運行、可走動範圍 |
| `src/weapons/` | 外彈道、射表、彈丸、特效 |
| `src/stations.js` | 各崗位（主砲、機槍、指揮台、測距儀）與目標簿 |
| `src/data/weapons.js` | 武器史料數據 |
