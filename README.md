<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="assets/hero-mobile-light.svg?v=d68ea858a8">
  <source media="(max-width: 640px)" srcset="assets/hero-mobile-dark.svg?v=2ba183b105">
  <source media="(prefers-color-scheme: light)" srcset="assets/hero-light.svg?v=c2782bc85c">
  <img src="assets/hero-dark.svg?v=78052c9e5c" width="100%" alt="Nisconder · 本地优先开发工具与系统实验">
</picture>

专注**本地优先开发工具**、**供应链安全检查**与**计算机系统实验**——从排查异常，到把排查过程做成顺手、可核验的小工具。  
在 WSL 能访问而 Windows 却连不上服务时，用 [portdoc](https://github.com/nisconder/portdoc) 对照双端监听地址；在 [8086 Step Lab](https://nisconder.github.io/8086-step-lab/?demo=stack-order) 单步执行到第 4 条指令，就能直接看见 `PUSH AX` 把 `1234h` 写到了内存哪里。

<p align="center">
  <a href="https://nisconder.pages.dev/"><strong>个人网站</strong></a> ·
  <a href="https://nisconder.pages.dev/software/">软件目录</a> ·
  <a href="https://nisconder.pages.dev/articles/">技术笔记</a> ·
  <a href="https://nisconder.github.io/8086-step-lab/?demo=stack-order">运行 8086 栈实验 ↗</a>
</p>

### 按场景选工具 / 立即试用

| 你想解决的问题 | 推荐入口 | 运行方式与亮点 |
| :--- | :--- | :--- |
| 安装 npm 包前先查危险脚本与文件 | [npm-safe](https://github.com/nisconder/npm-safe) | 本地静态 + 可选 LLM 审计，支持 CLI / CI / 桌面端 |
| 粘贴文本疑似藏有零宽字符或隐藏 HTML | [Paste X-Ray](https://nisconder.github.io/paste-xray/) | 浏览器纯本地显影，零安装即开即用 |
| 对比两个 npm tarball 归档文件差异 | [Pack Receipt](https://nisconder.github.io/pack-receipt/) | 浏览器纯本地生成文件 diff 热敏小票 |
| 查清本机 / WSL / Docker 端口归属 | [portdoc](https://github.com/nisconder/portdoc) | 对照 localhost、IPv4 与 IPv6 监听进程 |
| 排查 C/C++ 头文件多组宏与语言标准 | [ccwhy](https://github.com/nisconder/ccwhy) | 列出候选编译记录，逐项对比构建上下文 |
| Codex 与 Antigravity 跨端协同派单 | [Bifrost](https://github.com/nisconder/Bifrost) | Windows 原生 MCP + A2A 双向任务交接 |
| 观察 8086 寄存器、标志位与栈变化 | [8086 Step Lab](https://nisconder.github.io/8086-step-lab/?demo=stack-order) | 离线 16 位汇编教学实验，支持单步与回退 |

<!-- BEGIN:projects -->
<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="assets/section-owned-mobile-light.svg?v=3f26a8db1c">
  <source media="(max-width: 640px)" srcset="assets/section-owned-mobile-dark.svg?v=d3e39ab882">
  <source media="(prefers-color-scheme: light)" srcset="assets/section-owned-light.svg?v=7a600b2ca5">
  <img src="assets/section-owned-dark.svg?v=365146b104" width="100%" alt="自有开源项目：由 nisconder 原创开发与维护的工具和系统实验。">
</picture>

<a href="https://github.com/nisconder/npm-safe">
<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="assets/cards/npm-safe-mobile-light.svg?v=2789247c62">
  <source media="(max-width: 640px)" srcset="assets/cards/npm-safe-mobile-dark.svg?v=df7c20c5cc">
  <source media="(prefers-color-scheme: light)" srcset="assets/cards/npm-safe-light.svg?v=564c802223">
  <img src="assets/cards/npm-safe-dark.svg?v=f26ec44bce" width="100%" alt="npm-safe（nisconder/npm-safe）：在安装前检查 npm 包的脚本和文件，标出可疑之处。 · 自有项目 · 10 Stars · 1 Forks">
</picture>
</a>

<a href="https://github.com/nisconder/Bifrost">
<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="assets/cards/Bifrost-mobile-light.svg?v=bec065c46d">
  <source media="(max-width: 640px)" srcset="assets/cards/Bifrost-mobile-dark.svg?v=1d4457672c">
  <source media="(prefers-color-scheme: light)" srcset="assets/cards/Bifrost-light.svg?v=b1261a17d9">
  <img src="assets/cards/Bifrost-dark.svg?v=ed3c4aa0fd" width="100%" alt="Bifrost（nisconder/Bifrost）：让 Codex 与 Antigravity 互派任务，回传结果。 · 自有项目 · 3 Stars · 0 Forks">
</picture>
</a>

<a href="https://github.com/nisconder/portdoc">
<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="assets/cards/portdoc-mobile-light.svg?v=0ebfe001d3">
  <source media="(max-width: 640px)" srcset="assets/cards/portdoc-mobile-dark.svg?v=9fe829e446">
  <source media="(prefers-color-scheme: light)" srcset="assets/cards/portdoc-light.svg?v=3467a31287">
  <img src="assets/cards/portdoc-dark.svg?v=ab54a8d398" width="100%" alt="portdoc（nisconder/portdoc）：对照 IPv4 和 IPv6，查出本机端口由谁监听。 · 自有项目 · 4 Stars · 0 Forks">
</picture>
</a>

<a href="https://github.com/nisconder/ccwhy">
<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="assets/cards/ccwhy-mobile-light.svg?v=cc1e82fb32">
  <source media="(max-width: 640px)" srcset="assets/cards/ccwhy-mobile-dark.svg?v=1676192400">
  <source media="(prefers-color-scheme: light)" srcset="assets/cards/ccwhy-light.svg?v=5207ff2fe7">
  <img src="assets/cards/ccwhy-dark.svg?v=e7f051bfba" width="100%" alt="ccwhy（nisconder/ccwhy）：列出头文件的候选编译记录，对照语言标准和宏。 · 自有项目 · 1 Stars · 0 Forks">
</picture>
</a>

<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="assets/section-contrib-mobile-light.svg?v=09974625f5">
  <source media="(max-width: 640px)" srcset="assets/section-contrib-mobile-dark.svg?v=532a705180">
  <source media="(prefers-color-scheme: light)" srcset="assets/section-contrib-light.svg?v=e5718d2c21">
  <img src="assets/section-contrib-dark.svg?v=45eeb36027" width="100%" alt="上游开源贡献：经 PR API 逐条核验的外部仓库合并提交。">
</picture>

<a href="https://github.com/Escap1ng/VisualLaTeX">
<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="assets/cards/upstream/Escap1ng/VisualLaTeX-mobile-light.svg?v=dd61ca4bd0">
  <source media="(max-width: 640px)" srcset="assets/cards/upstream/Escap1ng/VisualLaTeX-mobile-dark.svg?v=4d98822e84">
  <source media="(prefers-color-scheme: light)" srcset="assets/cards/upstream/Escap1ng/VisualLaTeX-light.svg?v=b99d38980e">
  <img src="assets/cards/upstream/Escap1ng/VisualLaTeX-dark.svg?v=8e0f0e0527" width="100%" alt="VisualLaTeX（Escap1ng/VisualLaTeX）：多文件 LaTeX 可视化编辑与本机 PDF 编译。 · 贡献者 · 已核验 4 个合并 PR · 5 Stars · 2 Forks">
</picture>
</a>

<p align="right">已核验的合并贡献：<a href="https://github.com/Escap1ng/VisualLaTeX/pull/1" title="修复 LaTeX 导入数据丢失与 HTML 注入，补充回归测试">#1</a> · <a href="https://github.com/Escap1ng/VisualLaTeX/pull/2" title="扩展可视化编辑、多文件工作区及 LaTeX / PostScript PDF 编译">#2</a> · <a href="https://github.com/Escap1ng/VisualLaTeX/pull/3" title="Fix Studio editing, project import, and compilation regressions">#3</a> · <a href="https://github.com/Escap1ng/VisualLaTeX/pull/4" title="修复 XeLaTeX 在严格读取模式下拒绝主文件路径的问题">#4</a></p>

<a href="https://github.com/InfiniteScope/Keep-Vibe-Brot-Away">
<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="assets/cards/upstream/InfiniteScope/Keep-Vibe-Brot-Away-mobile-light.svg?v=1e89df6644">
  <source media="(max-width: 640px)" srcset="assets/cards/upstream/InfiniteScope/Keep-Vibe-Brot-Away-mobile-dark.svg?v=b23d2106f8">
  <source media="(prefers-color-scheme: light)" srcset="assets/cards/upstream/InfiniteScope/Keep-Vibe-Brot-Away-light.svg?v=7c12002554">
  <img src="assets/cards/upstream/InfiniteScope/Keep-Vibe-Brot-Away-dark.svg?v=342a82dc1a" width="100%" alt="Keep-Vibe-Brot-Away（InfiniteScope/Keep-Vibe-Brot-Away）：将 Agent 回合聚合为工作单元与证据洞察。 · 贡献者 · 已核验 4 个合并 PR · 3 Stars · 1 Forks">
</picture>
</a>

<p align="right">已核验的合并贡献：<a href="https://github.com/InfiniteScope/Keep-Vibe-Brot-Away/pull/2" title="修复事件链路与发布一致性">#2</a> · <a href="https://github.com/InfiniteScope/Keep-Vibe-Brot-Away/pull/5" title="实现 WorkUnit 聚合与证据化 Insight 纵向切片">#5</a> · <a href="https://github.com/InfiniteScope/Keep-Vibe-Brot-Away/pull/6" title="修复认知快照持久化与 Insight 展示一致性">#6</a> · <a href="https://github.com/InfiniteScope/Keep-Vibe-Brot-Away/pull/7" title="重构项目文档并明确当前能力边界">#7</a></p>
<!-- END:projects -->

> **更多小工具**：[npm-safe-forDSH](https://github.com/nisconder/npm-safe-forDSH)（DeepSeek Harness 安装前检查插件） · [git-auto-updater](https://github.com/nisconder/git-auto-updater)（上游仓库自动同步） · [jcli-toolkit](https://github.com/nisconder/jcli-toolkit)（Java CLI 工具集）

<a href="https://nisconder.pages.dev/articles/">
<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="assets/notes-mobile-light.svg?v=58aa0e2b3d">
  <source media="(max-width: 640px)" srcset="assets/notes-mobile-dark.svg?v=61d4255d6a">
  <source media="(prefers-color-scheme: light)" srcset="assets/notes-light.svg?v=faeaf2d249">
  <img src="assets/notes-dark.svg?v=45d9c7d7ea" width="100%" alt="技术笔记：计算机系统、工具开发与使用记录">
</picture>
</a>

<p align="center">
  <a href="https://nisconder.pages.dev/series/ics-8086/">ICS / 8086 复习系列</a> ·
  <a href="https://nisconder.pages.dev/software/">完整软件目录</a> ·
  <a href="https://github.com/nisconder/8086-step-lab">8086 Step Lab 源码</a>
</p>

### 公开活跃度与常用技术

<!-- BEGIN:stats -->
<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="assets/stats-mobile-light.svg?v=554a20f5d8">
  <source media="(max-width: 640px)" srcset="assets/stats-mobile-dark.svg?v=868f71df1f">
  <source media="(prefers-color-scheme: light)" srcset="assets/stats-light.svg?v=d95069ce73">
  <img src="assets/stats-dark.svg?v=867af2cd69" width="100%" alt="GitHub 公开数据：20 个公开仓库；自有非 Fork 仓库共 47 Stars、1 Forks；5 位关注者。每六小时自动更新，数据日期 2026-12-11。">
</picture>
<!-- END:stats -->

<!-- BEGIN:activity -->
<a href="https://github.com/nisconder?tab=overview">
<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="assets/activity-mobile-light.svg?v=32abdfd01e">
  <source media="(max-width: 640px)" srcset="assets/activity-mobile-dark.svg?v=6b0fa5773a">
  <source media="(prefers-color-scheme: light)" srcset="assets/activity-light.svg?v=80fc5fba56">
  <img src="assets/activity-dark.svg?v=6a745f2062" width="100%" alt="GitHub 贡献日历：近一年 808 次贡献；手机显示近半年。每六小时自动更新，数据日期 2026-12-11。">
</picture>
</a>
<!-- END:activity -->

<p align="center" class="tech-badges">
  <a href="https://www.typescriptlang.org/"><img src="https://img.shields.io/badge/TypeScript-3178C6?style=flat-square&amp;logo=typescript&amp;logoColor=white" height="22" alt="TypeScript"></a>
  <a href="https://developer.mozilla.org/docs/Web/JavaScript"><img src="https://img.shields.io/badge/JavaScript-F7DF1E?style=flat-square&amp;logo=javascript&amp;logoColor=black" height="22" alt="JavaScript"></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3776AB?style=flat-square&amp;logo=python&amp;logoColor=white" height="22" alt="Python"></a>
  <a href="https://openjdk.org/"><img src="https://img.shields.io/badge/Java-ED8B00?style=flat-square&amp;logo=openjdk&amp;logoColor=white" height="22" alt="Java"></a>
  <a href="https://nodejs.org/"><img src="https://img.shields.io/badge/Node.js-5FA04E?style=flat-square&amp;logo=nodedotjs&amp;logoColor=white" height="22" alt="Node.js"></a>
  <a href="https://developer.mozilla.org/docs/Web/HTML"><img src="https://img.shields.io/badge/HTML5-E34F26?style=flat-square&amp;logo=html5&amp;logoColor=white" height="22" alt="HTML5"></a>
  <a href="https://developer.mozilla.org/docs/Web/CSS"><img src="https://img.shields.io/badge/CSS-663399?style=flat-square&amp;logo=css&amp;logoColor=white" height="22" alt="CSS"></a>
  <a href="https://git-scm.com/"><img src="https://img.shields.io/badge/Git-F05032?style=flat-square&amp;logo=git&amp;logoColor=white" height="22" alt="Git"></a>
</p>

<p align="center"><sub>公开仓库与贡献日历每 6 小时由 GitHub Actions 自动同步本地快照并重新渲染；个人统计仅计入自有非 Fork 仓库，上游贡献经 PR API 逐条核验。</sub></p>
