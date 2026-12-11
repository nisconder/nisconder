<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="assets/probe-mobile-light.svg?v=f26e9c545b">
  <source media="(max-width: 640px)" srcset="assets/probe-mobile-dark.svg?v=3414ebbeb7">
  <source media="(prefers-color-scheme: light)" srcset="assets/probe-light.svg?v=4e795c88ed">
  <img src="assets/probe-dark.svg?v=e250ceb89e" width="100%" alt="nisconder — 逻辑分析仪探头：8086 PUSH AX 小端序压栈采样">
</picture>

像逻辑分析仪的探头一样贴近底层：把隐藏的 Unicode、跨端监听端口与 16 位栈帧状态拉出来看清。

[个人网站](https://nisconder.pages.dev/) · [软件目录](https://nisconder.pages.dev/software/) · [技术笔记](https://nisconder.pages.dev/articles/) · [ICS / 8086 复习系列](https://nisconder.pages.dev/series/ics-8086/)

---

### 浏览器探针 · 打开即测

纯本地处理粘贴文本、归档与汇编执行状态，不上传数据：

- **[8086 Step Lab](https://nisconder.github.io/8086-step-lab/?demo=stack-order)** · `PUSH AX (1234h)` → `SP: FFFEh→FFFCh`，`[FFFCh]=34h [FFFDh]=12h`，支持单步与回退（[源码](https://github.com/nisconder/8086-step-lab)）
- **[Paste X-Ray](https://nisconder.github.io/paste-xray/)** · `"na\u200Bme"` → `6E 61 [E2 80 8B · ZWSP] 6D 65`，显影零宽字符、双向控制符与隐藏 HTML（[源码](https://github.com/nisconder/paste-xray)）
- **[Pack Receipt](https://nisconder.github.io/pack-receipt/)** · `A.tgz ↔ B.tgz` → 本地拆解 npm tarball 文件树并生成版本差异核对单（[源码](https://github.com/nisconder/pack-receipt)）

<!-- BEGIN:projects -->
### 自有工具

- <a href="https://github.com/nisconder/npm-safe"><strong>npm-safe</strong></a> · <code>TypeScript</code> · <code>10★ · 1 Fork</code> — 在安装前检查 npm 包的脚本和文件，标出可疑之处
- <a href="https://github.com/nisconder/Bifrost"><strong>Bifrost</strong></a> · <code>C#</code> · <code>3★</code> — 让 Codex 与 Antigravity 互派任务，回传结果
- <a href="https://github.com/nisconder/portdoc"><strong>portdoc</strong></a> · <code>JavaScript</code> · <code>4★</code> — 对照 IPv4 和 IPv6，查出本机端口由谁监听
- <a href="https://github.com/nisconder/ccwhy"><strong>ccwhy</strong></a> · <code>JavaScript</code> · <code>1★</code> — 列出头文件的候选编译记录，对照语言标准和宏

### 上游贡献

- <a href="https://github.com/Escap1ng/VisualLaTeX"><strong>Escap1ng/VisualLaTeX</strong></a> · <code>JavaScript</code> · <code>5★ · 2 Fork</code> — 多文件 LaTeX 可视化编辑与本机 PDF 编译（贡献者 · 已核验 4 个合并 PR：<a href="https://github.com/Escap1ng/VisualLaTeX/pull/1" title="修复 LaTeX 导入数据丢失与 HTML 注入，补充回归测试">#1</a> · <a href="https://github.com/Escap1ng/VisualLaTeX/pull/2" title="扩展可视化编辑、多文件工作区及 LaTeX / PostScript PDF 编译">#2</a> · <a href="https://github.com/Escap1ng/VisualLaTeX/pull/3" title="Fix Studio editing, project import, and compilation regressions">#3</a> · <a href="https://github.com/Escap1ng/VisualLaTeX/pull/4" title="修复 XeLaTeX 在严格读取模式下拒绝主文件路径的问题">#4</a>）
- <a href="https://github.com/InfiniteScope/Keep-Vibe-Brot-Away"><strong>InfiniteScope/Keep-Vibe-Brot-Away</strong></a> · <code>Rust</code> · <code>3★ · 1 Fork</code> — 将 Agent 回合聚合为工作单元与证据洞察（贡献者 · 已核验 4 个合并 PR：<a href="https://github.com/InfiniteScope/Keep-Vibe-Brot-Away/pull/2" title="修复事件链路与发布一致性">#2</a> · <a href="https://github.com/InfiniteScope/Keep-Vibe-Brot-Away/pull/5" title="实现 WorkUnit 聚合与证据化 Insight 纵向切片">#5</a> · <a href="https://github.com/InfiniteScope/Keep-Vibe-Brot-Away/pull/6" title="修复认知快照持久化与 Insight 展示一致性">#6</a> · <a href="https://github.com/InfiniteScope/Keep-Vibe-Brot-Away/pull/7" title="重构项目文档并明确当前能力边界">#7</a>）
<!-- END:projects -->

> 其他工具：[npm-safe-forDSH](https://github.com/nisconder/npm-safe-forDSH)（DeepSeek Harness 安装前检查插件） · [git-auto-updater](https://github.com/nisconder/git-auto-updater)（自动同步上游仓库） · [jcli-toolkit](https://github.com/nisconder/jcli-toolkit)（Java CLI 工具集）

---

### 公开遥测与采样

<!-- BEGIN:stats -->
<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="assets/stats-mobile-light.svg?v=c9ac8d657c">
  <source media="(max-width: 640px)" srcset="assets/stats-mobile-dark.svg?v=5008064051">
  <source media="(prefers-color-scheme: light)" srcset="assets/stats-light.svg?v=217e0d482a">
  <img src="assets/stats-dark.svg?v=35fd11fe8f" width="100%" alt="GitHub 公开数据：20 个公开仓库；自有非 Fork 仓库共 47 Stars、1 Forks；5 位关注者。每六小时自动更新，数据日期 2026-12-11。">
</picture>
<!-- END:stats -->

<!-- BEGIN:activity -->
<a href="https://github.com/nisconder?tab=overview">
<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="assets/activity-mobile-light.svg?v=1541106dca">
  <source media="(max-width: 640px)" srcset="assets/activity-mobile-dark.svg?v=275888d062">
  <source media="(prefers-color-scheme: light)" srcset="assets/activity-light.svg?v=6df9b00a42">
  <img src="assets/activity-dark.svg?v=5d730c4d71" width="100%" alt="GitHub 贡献日历：近一年 808 次贡献；手机显示近半年。每六小时自动更新，数据日期 2026-12-11。">
</picture>
</a>
<!-- END:activity -->

<sub>常用栈：TypeScript · JavaScript · Python · C# · Java · Node.js · Git。公开遥测与贡献信号每 6 小时由 GitHub Actions 自动刷新，个人 Stars / Forks 仅计入自有非 Fork 仓库，上游贡献经 PR API 逐条核验。</sub>
