<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="assets/masthead-mobile-light.svg?v=155cf34af6">
  <source media="(max-width: 640px)" srcset="assets/masthead-mobile-dark.svg?v=4e7b3c9c0c">
  <source media="(prefers-color-scheme: light)" srcset="assets/masthead-light.svg?v=f0f67fccf3">
  <img src="assets/masthead-dark.svg?v=0dac5afb6f" width="100%" alt="nisconder — local-first tools & systems notes">
</picture>

写**本地优先的开发工具**，也做**计算机系统小实验**。  
从具体问题里长出来的小软件：WSL 能通而 Windows 连不上服务时，用 `portdoc` 对照双端监听地址；在 8086 栈实验里单步走到第 4 条指令，就能看见 `PUSH AX` 把 `1234h` 写到了内存哪里。

[个人网站](https://nisconder.pages.dev/) · [软件目录](https://nisconder.pages.dev/software/) · [技术笔记](https://nisconder.pages.dev/articles/) · [ICS / 8086 复习系列](https://nisconder.pages.dev/series/ics-8086/)

---

### 在线即用

打开浏览器即可试用，数据全部在本地处理：

- **[8086 Step Lab](https://nisconder.github.io/8086-step-lab/?demo=stack-order)** — 离线 16 位汇编教学实验，单步、回退并实时观察寄存器、标志位与栈（[源码](https://github.com/nisconder/8086-step-lab)）
- **[Paste X-Ray](https://nisconder.github.io/paste-xray/)** — 显影粘贴文本中的零宽字符、双向控制符、异常空白与隐藏 HTML（[源码](https://github.com/nisconder/paste-xray)）
- **[Pack Receipt](https://nisconder.github.io/pack-receipt/)** — 本地对照两个 npm tarball 归档的文件差异，生成核对小票（[源码](https://github.com/nisconder/pack-receipt)）

<!-- BEGIN:projects -->
### 自有工具

- <a href="https://github.com/nisconder/npm-safe"><strong>npm-safe</strong></a> — 在安装前检查 npm 包的脚本和文件，标出可疑之处（<code>TypeScript</code> · 10★ · 1 Fork）
- <a href="https://github.com/nisconder/Bifrost"><strong>Bifrost</strong></a> — 让 Codex 与 Antigravity 互派任务，回传结果（<code>C#</code> · 3★）
- <a href="https://github.com/nisconder/portdoc"><strong>portdoc</strong></a> — 对照 IPv4 和 IPv6，查出本机端口由谁监听（<code>JavaScript</code> · 4★）
- <a href="https://github.com/nisconder/ccwhy"><strong>ccwhy</strong></a> — 列出头文件的候选编译记录，对照语言标准和宏（<code>JavaScript</code> · 1★）

### 上游贡献

- <a href="https://github.com/Escap1ng/VisualLaTeX"><strong>Escap1ng/VisualLaTeX</strong></a> — 多文件 LaTeX 可视化编辑与本机 PDF 编译（<code>JavaScript</code> · 5★ · 2 Fork · 贡献者 · 已核验 4 个合并 PR：<a href="https://github.com/Escap1ng/VisualLaTeX/pull/1" title="修复 LaTeX 导入数据丢失与 HTML 注入，补充回归测试">#1</a> · <a href="https://github.com/Escap1ng/VisualLaTeX/pull/2" title="扩展可视化编辑、多文件工作区及 LaTeX / PostScript PDF 编译">#2</a> · <a href="https://github.com/Escap1ng/VisualLaTeX/pull/3" title="Fix Studio editing, project import, and compilation regressions">#3</a> · <a href="https://github.com/Escap1ng/VisualLaTeX/pull/4" title="修复 XeLaTeX 在严格读取模式下拒绝主文件路径的问题">#4</a>）
- <a href="https://github.com/InfiniteScope/Keep-Vibe-Brot-Away"><strong>InfiniteScope/Keep-Vibe-Brot-Away</strong></a> — 将 Agent 回合聚合为工作单元与证据洞察（<code>Rust</code> · 3★ · 1 Fork · 贡献者 · 已核验 4 个合并 PR：<a href="https://github.com/InfiniteScope/Keep-Vibe-Brot-Away/pull/2" title="修复事件链路与发布一致性">#2</a> · <a href="https://github.com/InfiniteScope/Keep-Vibe-Brot-Away/pull/5" title="实现 WorkUnit 聚合与证据化 Insight 纵向切片">#5</a> · <a href="https://github.com/InfiniteScope/Keep-Vibe-Brot-Away/pull/6" title="修复认知快照持久化与 Insight 展示一致性">#6</a> · <a href="https://github.com/InfiniteScope/Keep-Vibe-Brot-Away/pull/7" title="重构项目文档并明确当前能力边界">#7</a>）
<!-- END:projects -->

> 其他开源工具：[npm-safe-forDSH](https://github.com/nisconder/npm-safe-forDSH)（DeepSeek Harness 安装前检查插件） · [git-auto-updater](https://github.com/nisconder/git-auto-updater)（自动同步上游仓库） · [jcli-toolkit](https://github.com/nisconder/jcli-toolkit)（Java CLI 小工具集）

---

### 近期活跃

<!-- BEGIN:stats -->
<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="assets/stats-mobile-light.svg?v=f58da4372e">
  <source media="(max-width: 640px)" srcset="assets/stats-mobile-dark.svg?v=f01119b6b1">
  <source media="(prefers-color-scheme: light)" srcset="assets/stats-light.svg?v=f72c546cd3">
  <img src="assets/stats-dark.svg?v=91d4b39c71" width="100%" alt="GitHub 公开数据：20 个公开仓库；自有非 Fork 仓库共 47 Stars、1 Forks；5 位关注者。每六小时自动更新，数据日期 2026-12-11。">
</picture>
<!-- END:stats -->

<!-- BEGIN:activity -->
<a href="https://github.com/nisconder?tab=overview">
<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="assets/activity-mobile-light.svg?v=ce848972a5">
  <source media="(max-width: 640px)" srcset="assets/activity-mobile-dark.svg?v=6baab8a46f">
  <source media="(prefers-color-scheme: light)" srcset="assets/activity-light.svg?v=c2bf3e8500">
  <img src="assets/activity-dark.svg?v=c8eeeabe64" width="100%" alt="GitHub 贡献日历：近一年 808 次贡献；手机显示近半年。每六小时自动更新，数据日期 2026-12-11。">
</picture>
</a>
<!-- END:activity -->

<sub>常用语言与环境：TypeScript · JavaScript · Python · C# · Java · Node.js · Git。公开统计与贡献点阵每 6 小时由 GitHub Actions 自动刷新，个人 Stars / Forks 仅计入自有非 Fork 仓库，上游贡献经 PR API 逐条核验。</sub>
