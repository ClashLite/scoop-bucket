# Clash Lite · Scoop

Windows x64 / ARM64 · [安装 Scoop](https://scoop.sh/)

```powershell
scoop bucket add clashlite https://github.com/ClashLite/scoop-bucket
scoop install clashlite/clashlite
```

更新前先从托盘退出应用。运行 `scoop update` 后执行 `scoop update clashlite`。卸载用 `scoop uninstall clashlite`。

## 版本同步

安装包来自 [Clash Lite 正式版](https://github.com/ClashLite/Clash-Lite/releases)，按架构校验 SHA-256。只选择版本号最高的正式版或正式修复版。同版本号下优先选择带有 `-fix` 的修复版，跳过草稿、预发布和其他后缀。每 6 小时检查一次，也可在 Actions 手动运行 Stable release。新版本通过安装和卸载测试后自动更新清单。此仓库不托管安装包，不发布客户端版本。
