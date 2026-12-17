# Tripo Studio 生成证据 — Skyforge Workshop

- 日期：2026-12-16（北京时间 23:01–23:21 生成；Tripo 页面时间戳为 UTC 15:01 / 15:12）
- 工具：Tripo Studio（studio.tripo3d.ai/workspace/generate），Text-to-3D，AI Model H3.5，HD Model
- 账号：Elena Marsh 的 Tripo 免费档账号
- 余额：生成前 **200** 积分 → 机器人后 **130** → 浮岛后 **60**（wallet 接口 `total_credit` 实查 + 页面顶栏一致）
- 总消耗：**140** 积分（单次 Generate 标价 70，预算上限 150，未超支，未绑卡，未付费）

## 资产 1：机器人（已完成）

- Prompt：`cute low-poly robot with round head and crane arm, game asset, stylized`
- 消耗：70 积分（200 → 130）
- 结果：白色圆头机器人，蓝色发光面屏/双眼，橙色耳罩，胸口通风口；页面显示 Faces 4,991,982 / Vertices 2,579,950（HD 模型，面数远高于 low-poly，入游戏需减面/重拓扑）
- 模型 ID：`a0f025a2-cffd-4b53-b075-348f8dee119a`
- GLB：`tripo_pbr_model_a0f025a2-cffd-4b53-b075-348f8dee119a_meshopt.glb`，43,445,380 字节（约 41 MB，>20 MB，未入库；在 Tripo Studio Assets 中可 Export 导出，下载链接为限时签名链接故不记录）
- 截图：`tripo-robot-prompt.png`（prompt 输入）、`tripo-robot.png`（生成结果 + 余额 130）、`tripo-robot-assets.png`（Assets 面板）

## 资产 2：浮岛工坊（已完成）

- Prompt：`floating island with tiny workshop hut, low-poly game asset`
- 消耗：70 积分（130 → 60）
- 结果：Assets 面板缩略图可见小屋立于浮岛之上（时间戳 12-16 15:12 UTC）；生成完成时页面出现 Export / Faces 信息。补拍截图时 3D 查看器尚在加载，缩略图与余额 60 均在画面内。
- 模型 ID：`a8e6ec5b-7460-4609-bed3-1e44492b1b0f`
- GLB：`tripo_pbr_model_a8e6ec5b-7460-4609-bed3-1e44492b1b0f_meshopt.glb`，48,157,972 字节（约 46 MB，>20 MB，未入库；在 Tripo Studio Assets 中可 Export 导出，下载链接为限时签名链接故不记录）
- 截图：`tripo-island-prompt.png`（prompt 输入）、`tripo-island.png`（Assets 面板：浮岛缩略图 + 机器人缩略图 + 余额 60）

## 备注

- 25,000 Studio Credits 申请仍在审核中，本次使用的是免费档 200 积分，剩余 60。
- 两个模型均为 HD 高面数版本，直接进 Three.js 需先在 Tripo 内做 Smart Mesh / Retopology 减面，或导出后本地减面；导出 GLB 本身不额外扣积分（Export 按钮已可用，未实际导出下载，因文件 >20 MB 且游戏已上线）。

## 批量资产阶段 — 2026-12-17（25,000 积分到账后）

- 25,000 Studio Credits 已到账，余额 25,060；premium 试用到 2027-01-29（wallet 接口实查）。
- 工具：Tripo Studio Text-to-3D，AI Model H3.5（v3.5-20261108）。
- HD 版 Wind Golem（face_limit 5,000,000 / texture extreme / geometry detailed，UI 生成）：
  prompt `massive wind golem boss made of swirling storm clouds and ancient stone, glowing cyan core, low-poly game asset, stylized`，
  task `3612c036-35c5-4116-a930-208042cd638c`，project `ef84a7fd-2f8a-4dbc-96bc-fbd9c4c48d37`，实际扣费 **0**（Generate 标价 80 划至 0，余额生成前后均为 25,060）。截图 `tripo-golem-prompt.png`。
- 游戏版资产 15 个（face_limit 25,000 / texture standard / geometry standard），单价 **45 积分/个**（余额差实测：13 个共 585，另 2 个共 90），合计 **675 积分**，余额 25,060 → **24,385**。未绑卡、未付费。
- 全部 success，模型 GLB 已下载并优化（贴图缩至 512px JPEG，单文件约 260–410KB）入库 `assets/models/`，封面缩略图 `assets/thumbs/`，资产库总览 `tripo-asset-library.jpg`，Assets 面板截图 `tripo-batch-assets.png`。

| 资产 | Prompt | Task ID |
|---|---|---|
| head-scout | cute robot head with round white helmet and blue glowing visor eyes, single part, low-poly game asset, stylized | bb687c6d-1f5e-430a-89a5-bea621d7b8fb |
| head-antenna | robot head with tall antenna and orange ear discs, single part, low-poly game asset, stylized | d54fa1a4-6b2c-4a9a-90a5-c33108b5ae61 |
| head-visor | sleek robot head with wide cyan visor and fin crest, single part, low-poly game asset, stylized | 9772f849-98d7-4338-b818-b67c6493bc87 |
| core-fusion | glowing green fusion reactor core in brass cage, robot chest part, low-poly game asset, stylized | 22b692fa-7ea0-4507-bfad-6eaf7a2364a5 |
| core-crystal | floating cyan crystal energy core with metal rings, robot part, low-poly game asset, stylized | ad7108fd-1b6a-4e7b-94a2-d5e224557ed0 |
| core-gear | steampunk gear heart core with copper pipes, robot part, low-poly game asset, stylized | a79dca53-1d6c-4123-91ea-280395f66d33 |
| limb-crane | robot crane arm with claw gripper, single limb part, low-poly game asset, stylized | 631ca6e0-b076-42fa-9ca8-4f14eebe4146 |
| limb-spring | robot spring leg with big foot, single limb part, low-poly game asset, stylized | b72cffe8-5f1a-484e-94d4-46f744e66ce4 |
| limb-wing | mechanical gale wing with feather plates, robot part, low-poly game asset, stylized | 1d9860a1-a131-4db2-8f7c-af0325dc4d22 |
| storm-rock | dark floating storm rock with purple lightning crystals, low-poly game asset, stylized | a8d9cfea-670b-4a0e-b2d2-f774bde07386 |
| airship | tiny wooden sky skiff airship with balloon and propeller, low-poly game asset, stylized | 3f66b593-f31f-4ea2-ba3f-808333959e29 |
| golden-part | shiny golden robot gear part with star emblem, low-poly game asset, stylized | c37fe3b9-129f-4cb0-a99b-bfea350d1041 |
| island-variant | floating island with windmill and tiny dock, low-poly game asset, stylized | fac2888c-ea0d-4dcf-86c7-0ed9a8b6d22f |
| golem-game | massive wind golem boss made of swirling storm clouds and ancient stone, glowing cyan core, low-poly game asset, stylized | 356eb0c0-d9ac-4f65-97b4-298b240b4e18 |
| robot-game | cute low-poly robot with round head and crane arm, game asset, stylized | 28bc9e56-e49e-4913-bd97-2b5663d49609 |

游戏内实际使用：airship（玩家飞艇）、island-variant（浮岛）、head-scout/core-fusion/limb-crane/golden-part（掉落零件）、storm-rock（障碍）、robot-game（拼装/Boss 战主角）、golem-game（Boss）；其余变体用于拼装卡片缩略图与资产库展示。
