#!/usr/bin/env python3
"""Sync every app in apps.json from GitHub Releases, including prereleases.

Selection rules:
- Ignore draft releases only.
- Accept both stable and prerelease releases.
- Select the newest release that actually contains an IPA asset.
- Paginate the Releases API so repositories with more than 100 releases are covered.
- Keep existing app metadata (bundle ID, icon, localized description) intact.
"""
import json
import os
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPS_FILE = os.path.join(ROOT, "apps.json")
TOKEN = os.environ.get("GITHUB_TOKEN", "")

# Existing source apps and their canonical GitHub repositories.
REPOSITORIES = {
    "PiliPlus": "bggRGjQaUbCoE/PiliPlus",
    "Feather": "CLARATION/Feather",
    "PvZ Hybrid": "Dey410/PvZ-Hybrid-For-iOS",
    "Kazumi": "Predidit/Kazumi",
    "Gopeed": "GopeedLab/gopeed",
    "TiebaPure": "infinityf4p/TiebaPure-iOS",
    "Cilicili": "Rone89/cilicili",
    "Melox": "youshen2/MeloX",
    "Open Reading": "miloquinn/origo-x",
    "Pixiv-SwiftUI": "Eslzzyl/Pixiv-SwiftUI",
}

# Additional apps managed by the release synchronizer.
ADDITIONAL_APPS = [
    {"name":"GuoDuo","repo":"81199000/GuoDuo","icon":"https://raw.githubusercontent.com/Lianolt/liano-app-store/main/appicon/GuoDuo.png","description":"GuoDuo iOS 客户端。","bundle":"me.rrmm.hongguo"},
    {"name":"iBuilder","repo":"Absenti/iBuilder","icon":"https://raw.githubusercontent.com/Lianolt/liano-app-store/main/appicon/ibuilder.png","description":"在 iPhone 上将自己拥有的 Nintendo Switch 游戏构建为原生 iOS 应用；不包含游戏、密钥或固件。","bundle":"dev.ibuilder.app"},
    {"name":"轻哩","repo":"liuliuya2333/LiLite","icon":"https://raw.githubusercontent.com/Lianolt/liano-app-store/main/appicon/LiLite.PNG","description":"轻哩（LiLite）iOS 客户端。","bundle":"com.liuliuya.PiliNative"},
    {"name":"i 短剧","repo":"my-name-is-alan/iDuanJu","icon":"https://raw.githubusercontent.com/Lianolt/liano-app-store/main/appicon/iDuanju.png","description":"i 短剧 iOS 客户端。","bundle":"com.local.STV"},
    {"name":"DSH Go","repo":"ccch1mneyyy/dsh-Go","icon":"https://raw.githubusercontent.com/Lianolt/liano-app-store/main/appicon/DSH-Go.png","description":"DSH Go iOS 客户端。","bundle":"io.github.ccch1mneyyy.dshgo"},
    {"name":"Erosion","repo":"Kianuni/Erosion-CN","icon":"https://raw.githubusercontent.com/Lianolt/liano-app-store/main/appicon/Erosion.PNG","description":"Erosion 中文版 iOS 客户端。","bundle":"com.jbdotparty.Erosion"},
    {"name":"DuoDuo","repo":"81199000/DouDuo","icon":"https://raw.githubusercontent.com/Lianolt/liano-app-store/main/appicon/DuoDuo.png","description":"第三方抖音客户端，支持视频浏览、搜索、评论、直播及收藏等功能。","bundle":"me.rrmm.douduo"},
    {"name":"酷安 lite","repo":"coolapk-desktop/coolapk-desktop","icon":"https://raw.githubusercontent.com/Lianolt/liano-app-store/main/appicon/coolapk.PNG","description":"酷安桌面版轻量客户端。","bundle":"com.coolapk.desktop"},
    {"name":"HGhubX","repo":"zxsos/HGhubX","icon":"https://raw.githubusercontent.com/Lianolt/liano-app-store/main/appicon/HGhubX.png","description":"HGhubX iOS 客户端。","bundle":"com.hghubx.app"},
    {"name":"itchPocket","repo":"Liano1125/Itch","icon":"https://raw.githubusercontent.com/Lianolt/liano-app-store/main/appicon/itchPocket.PNG","description":"itchPocket：管理 itch.io 游戏库、作者动态与 Ren’Py 游戏的 iOS 应用。","bundle":"com.liano.itchPocket"},
    {"name":"Cloudn","repo":"mengangs/Cloudn","icon":"https://raw.githubusercontent.com/Lianolt/liano-app-store/main/appicon/cloudn.PNG","description":"Cloudn：网盘分享、短视频与网页视频解析、预览和高速下载工具。","bundle":"com.mengangs.Cloudn"},
    {"name":"App","repo":"pxx917144686/APP","icon":"https://raw.githubusercontent.com/Lianolt/liano-app-store/main/appicon/App%20Decryption.png","description":"App：iOS 应用下载、管理与解密工具。","bundle":"com.pxx917144686.App"},
    {"name":"Unbound","repo":"marioparaschiv/unbound","icon":"https://raw.githubusercontent.com/Lianolt/liano-app-store/main/appicon/Unbound.PNG","description":"Unbound 是一款面向移动端 Discord 的客户端修改工具，可为官方 Discord 应用安装插件、主题、字体和图标包。","bundle":"app.unbound.ios"},
    {"name":"Awe","repo":"huami1314/Awe","icon":"https://raw.githubusercontent.com/Lianolt/liano-app-store/main/appicon/Awe.png","description":"Awe 是一款适配 iPhone Duo 与普通 iPhone 的第三方抖音客户端，支持视频流、弹幕、倍速、画中画及互动功能。","bundle":"com.huami.awe"},
    {"name":"PixAP","repo":"Duke486/PixAP","icon":"https://raw.githubusercontent.com/Lianolt/liano-app-store/main/appicon/PixAP.PNG","description":"PixAP 是专为 Apple 设备设计的原生 Pixiv 第三方客户端，支持插画、漫画、动图与小说浏览，并提供离线查看、AI 翻译、内容过滤与本地统计等功能。","bundle":"com.duke486.pixez.ipad"},
    {"name":"文析助手","repo":"z7786/wenxi","icon":"https://raw.githubusercontent.com/Lianolt/liano-app-store/main/appicon/WenXi.png","description":"文析助手（AsterLink）是一款跨平台网盘解析与管理工具，支持多家主流网盘的分享链接解析、资源搜索、文件管理、上传下载、在线播放及局域网互传。","bundle":"com.asterlink.app"},
    {"name":"Facet","repo":"huami1314/Facet","icon":"https://raw.githubusercontent.com/Lianolt/liano-app-store/main/appicon/Facet.png","description":"iOS 系统自定义工具，支持钱包卡面、应用图标、状态栏、系统偏好与相机开关等功能。","bundle":"com.huami.facet"},
    {"name":"WCLab","repo":"huami1314/WCLab","icon":"https://raw.githubusercontent.com/Lianolt/liano-app-store/main/appicon/WCLab.png","description":"微信实验室：在 iPhone 上直接开关微信灰度实验，修改微信本地实验缓存，无需注入、重签微信或越狱。","bundle":"com.huami.wclab"},
    {"name":"MiniWatts","repo":"ResistanceTo/MiniWatts","icon":"https://raw.githubusercontent.com/Lianolt/liano-app-store/main/appicon/MiniWatts.png","description":"iPhone 和 iPad 电池、充电与温度监测工具，可查看充电器输入功率、电池实际获得功率、能量损耗及设备温度传感器数据。","bundle":"org.zhaohe.MiniWatts"},
    {"name":"WQFiles","repo":"kolbicz/WQFiles","icon":"https://raw.githubusercontent.com/Lianolt/liano-app-store/main/appicon/WQ%20Files.png","description":"WQ Files：iOS 文件浏览器、应用数据管理与缓存清理工具。","bundle":"cz.kolbi.wqfiles"},
    {"name":"OpenMinis","repo":"OpenMinis/OpenMinis","icon":"https://raw.githubusercontent.com/Lianolt/liano-app-store/main/appicon/Minis.png","description":"OpenMinis（Minis）是一款开源的端侧 AI Agent 应用，集成 Linux Shell、浏览器自动化、技能、持久记忆及 iOS 系统工具。","bundle":"com.openminis.app","asset_contains":"group-jit"},
    {"name":"WQGuard","repo":"Kianuni/WQGuard","icon":"https://raw.githubusercontent.com/Lianolt/liano-app-store/main/appicon/WQGuard.png","description":"WQGuard 是一款面向 iOS 的只读安全检测工具，可审查侧载 IPA、检测应用沙盒与签名风险，并提供固件 CVE 暴露检查。","bundle":"com.wqguard.app"},
    {"name":"Samae","repo":"Mikasa-san/Samae","icon":"https://raw.githubusercontent.com/Lianolt/liano-app-store/main/appicon/Samae.png","description":"Samae 是一款面向 iOS 的系统定制与高级工具箱，提供 MobileGestalt 设备能力调整、系统开关、壁纸管理、主题与清理等功能。","bundle":"com.hitori.samae"},
    {"name":"GitVault","repo":"yfgqh/gitvault","icon":"https://raw.githubusercontent.com/Lianolt/liano-app-store/main/appicon/Gitvault.png","description":"GitVault 是一款面向 iOS 的 GitHub 客户端与开源项目收藏管理工具。","bundle":"com.yfgqh.gitvault"},
]

def request_json(url, attempts=4):
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "Liano-iPASource-Sync",
    }
    if TOKEN:
        headers["Authorization"] = "Bearer " + TOKEN
    for attempt in range(attempts):
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=60) as response:
                return json.load(response)
        except urllib.error.HTTPError as exc:
            if exc.code not in (403, 429, 500, 502, 503, 504) or attempt == attempts - 1:
                raise
            retry_after = int(exc.headers.get("Retry-After", "0") or "0")
            time.sleep(max(retry_after, 2 ** attempt))
        except (urllib.error.URLError, TimeoutError):
            if attempt == attempts - 1:
                raise
            time.sleep(2 ** attempt)
    raise RuntimeError("GitHub API request failed after retries: " + url)

def newest_release_with_ipa(repo, asset_contains=None):
    page = 1
    while True:
        url = f"https://api.github.com/repos/{repo}/releases?per_page=100&page={page}"
        releases = request_json(url)
        if not isinstance(releases, list):
            raise RuntimeError(f"Unexpected Releases API response for {repo}: {releases}")
        for release in releases:
            if release.get("draft"):
                continue
            ipa_assets = [
                asset for asset in release.get("assets", [])
                if asset.get("name", "").lower().endswith(".ipa")
                and asset.get("browser_download_url")
                and int(asset.get("size") or 0) > 0
                and (not asset_contains or asset_contains.lower() in asset.get("name", "").lower())
            ]
            if ipa_assets:
                return release, ipa_assets[0]
        if len(releases) < 100:
            return None, None
        page += 1

def main():
    with open(APPS_FILE, "r", encoding="utf-8") as f:
        source = json.load(f)

    apps = source.get("apps", [])
    by_name = {app.get("name"): app for app in apps}
    missing = [name for name in REPOSITORIES if name not in by_name]
    if missing:
        raise RuntimeError("Repository mapping refers to missing apps.json entries: " + ", ".join(missing))

    manifests = []
    for name, repo in REPOSITORIES.items():
        manifests.append({"name": name, "repo": repo, "bundle": None, "icon": None, "description": None})
    manifests.extend(ADDITIONAL_APPS)

    synced = 0
    skipped = []
    for item in manifests:
        name, repo = item["name"], item["repo"]
        current = by_name.get(name)
        if current is None:
            current = {
                "name": name,
                "bundleIdentifier": item.get("bundle") or "",
                "developerName": repo.split("/")[0],
                "localizedDescription": item.get("description") or "",
                "iconURL": item.get("icon") or "",
                "tintColor": "#000000",
            }
            apps.append(current)
            by_name[name] = current

        try:
            release, ipa = newest_release_with_ipa(repo, item.get("asset_contains"))
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                print(f"SKIP {name}: repository or Releases endpoint not found (HTTP 404): {repo}; preserving current metadata")
                skipped.append(name)
                continue
            raise

        if release is None:
            print(f"SKIP {name}: no non-draft Release with an IPA asset; preserving current metadata")
            skipped.append(name)
            continue

        tag = release.get("tag_name") or release.get("name") or "unknown"
        published = release.get("published_at") or release.get("created_at") or ""
        notes = release.get("body") or ""
        if release.get("prerelease"):
            notes = "⚠️ GitHub 预发行版本（非正式稳定版）\n\n" + notes

        # Preserve stable app identity and presentation metadata from apps.json.
        current.update({
            "name": name,
            "bundleIdentifier": current.get("bundleIdentifier") or item.get("bundle") or "",
            "developerName": current.get("developerName") or repo.split("/")[0],
            "version": tag,
            "versionDate": published,
            "versionDescription": notes,
            "localizedDescription": current.get("localizedDescription") or item.get("description") or "",
            "downloadURL": ipa["browser_download_url"],
            "iconURL": current.get("iconURL") or item.get("icon") or "",
            "tintColor": current.get("tintColor") or "#000000",
            "size": int(ipa["size"]),
            "versions": [{
                "version": tag,
                "date": published,
                "localizedDescription": notes,
                "downloadURL": ipa["browser_download_url"],
                "size": int(ipa["size"]),
            }],
        })
        channel = "预发行" if release.get("prerelease") else "正式版"
        print(f"SYNC {name}: {tag} [{channel}] {ipa['name']} {ipa['size']} bytes")
        synced += 1

    with open(APPS_FILE, "w", encoding="utf-8") as f:
        json.dump(source, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print(f"Release IPA sync complete: {synced}/{len(manifests)} apps updated")
    if skipped:
        print("Apps without an eligible IPA Release: " + ", ".join(skipped))

if __name__ == "__main__":
    main()
