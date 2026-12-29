# Liano's iPA Source

面向 iOS 侧载用户的第三方 IPA 软件源，收录开源项目及第三方应用。

## 添加软件源

- **名称：** Liano's ipasource
- **Identifier：** `com.Lianolt.ipasource`
- **软件源地址：**  
  `https://raw.githubusercontent.com/Lianolt/liano-app-store/main/apps.json`
- **总图标：**  
  `https://raw.githubusercontent.com/Lianolt/liano-app-store/main/appicon/AppStoreIcon.png`

将软件源地址添加到支持自定义源的侧载客户端即可。

## 当前收录软件

软件源收集了ios各个主流应用的第三方app（如第三方pixiv），目前共收录 **35 款应用**（以 `apps.json` 当前内容为准）：

1. PiliPlus
2. Feather
3. PvZ Hybrid
4. Kazumi
5. Gopeed
6. TiebaPure
7. Cilicili
8. Melox
9. Open Reading
10. Pixiv-SwiftUI
11. GuoDuo
12. iBuilder
13. 轻哩
14. DSH Go（deepseek 智能体）
15. Erosion
16. DuoDuo
17. 酷安 lite
18. HGhubX
19. i 短剧
20. itchPocket
21. Cloudn
22. App
23. Facet
24. WCLab
25. BCD Game
26. MiniWatts
27. WQFiles
28. OpenMinis
29. WQGuard
30. Samae
31. GitVault
32. Unbound
33. Awe
34. PixAP
35. 文析助手

## 自动更新

GitHub Actions 每天自动同步两次，也支持手动运行。

同步范围包括正式版和预发行版；跳过 Draft，并选择最新的、包含 IPA 文件的 Release。自动更新版本号、更新日志、下载地址及 IPA 文件大小。若单个软件仓库或 Releases 接口返回 404，会记录并跳过该软件，保留现有条目，继续同步其他软件；其他非 404 错误仍会使工作流失败，以便及时发现异常。

## 仓库结构

- `apps.json`：软件源数据。
- `appicon/`：软件源及应用图标。
- `scripts/sync_additional_apps.py`：Release 同步脚本。
- `.github/workflows/sync-all.yml`：自动同步工作流。

## 免责声明

本仓库仅整理并提供公开项目的 IPA 下载信息，不拥有所收录应用的代码、商标或版权。相关权利归原作者所有，请遵守项目许可证及所在地法律法规。

如需移除相关项目，请提交 Issue。
