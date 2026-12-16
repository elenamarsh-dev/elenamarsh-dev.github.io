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
