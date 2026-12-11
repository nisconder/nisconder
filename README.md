<!-- BEGIN:hero -->
<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="assets/emergence-mobile-light.svg?v=aae0b99814">
  <source media="(max-width: 640px)" srcset="assets/emergence-mobile-dark.svg?v=45816f5168">
  <source media="(prefers-color-scheme: light)" srcset="assets/emergence-light.svg?v=80c4b2414e">
  <img src="assets/emergence-dark.svg?v=66a05b4210" width="100%" alt="nisconder">
</picture>
<!-- END:hero -->

<!-- BEGIN:portal -->
<p><code>index</code> · <a href="https://nisconder.pages.dev/">个人网站</a> · <a href="https://nisconder.pages.dev/software/">软件目录</a> · <a href="https://nisconder.pages.dev/articles/">技术笔记</a> · <a href="https://nisconder.pages.dev/series/ics-8086/">ICS / 8086</a></p>
<blockquote>
  <p>做些能看清现场状态的小工具：查隐形字符、拆 npm 包、看端口谁在听、追编译宏，也写系统实验笔记。</p>
</blockquote>
<!-- END:portal -->

<!-- BEGIN:online -->
<details open>
  <summary><code>browser/</code> — 网页工具（全在浏览器本地运行）</summary>
  <dl>
    <dt><a href="https://nisconder.github.io/8086-step-lab/?demo=stack-order"><strong>8086 Step Lab</strong></a> · <a href="https://nisconder.github.io/8086-step-lab/?demo=stack-order">打开试用</a> · <a href="https://github.com/nisconder/8086-step-lab"><code>8086-step-lab</code></a></dt>
    <dd>单步执行并回退 16 位汇编，把寄存器、标志位与栈顺序的每步变化摊开看。</dd>
    <dt><a href="https://nisconder.github.io/paste-xray/"><strong>Paste X-Ray</strong></a> · <a href="https://nisconder.github.io/paste-xray/">打开试用</a> · <a href="https://github.com/nisconder/paste-xray"><code>paste-xray</code></a></dt>
    <dd>粘贴一段文本，当场照出零宽字符、双向控制符、异常空白和隐藏 HTML。</dd>
    <dt><a href="https://nisconder.github.io/pack-receipt/"><strong>Pack Receipt</strong></a> · <a href="https://nisconder.github.io/pack-receipt/">打开试用</a> · <a href="https://github.com/nisconder/pack-receipt"><code>pack-receipt</code></a></dt>
    <dd>在浏览器里拆开两个 npm tarball，逐文件核对目录树与增删差异。</dd>
  </dl>
</details>
<!-- END:online -->

<!-- BEGIN:projects -->
<details open>
  <summary><code>local/</code> — 本机工具与项目</summary>
  <dl>
    <dt><a href="https://github.com/nisconder/npm-safe"><strong><code>npm-safe</code></strong></a> · <sub>TypeScript · 10★ · 1 Fork · 2026&#8209;12&#8209;10</sub></dt>
    <dd>安装 npm 包前先做本地静态与脚本扫描，标出可疑安装钩子、外联与文件行为。</dd>
    <dt><a href="https://github.com/nisconder/Bifrost"><strong><code>Bifrost</code></strong></a> · <sub>C# · 3★ · 2026&#8209;12&#8209;05</sub></dt>
    <dd>Windows 本机用 MCP / A2A 连接 Codex 与 Antigravity，互相派工并回收结果。</dd>
    <dt><a href="https://github.com/nisconder/portdoc"><strong><code>portdoc</code></strong></a> · <sub>JavaScript · 4★ · 2026&#8209;12&#8209;01</sub></dt>
    <dd>对照 Windows 与 WSL 里的 localhost、IPv4 与 IPv6，查出本机端口究竟由谁监听。</dd>
    <dt><a href="https://github.com/nisconder/ccwhy"><strong><code>ccwhy</code></strong></a> · <sub>JavaScript · 1★ · 2026&#8209;12&#8209;02</sub></dt>
    <dd>翻出 C/C++ 头文件在构建数据库里的候选编译参数，对照语言标准与宏定义差异。</dd>
  </dl>
</details>

<details open>
  <summary><code>upstream/</code> — 上游修复与协作</summary>
  <dl>
    <dt><a href="https://github.com/Escap1ng/VisualLaTeX"><strong><code>Escap1ng/<wbr>VisualLaTeX</code></strong></a> · <sub>贡献者 · 已核验 4 个合并 PR · JavaScript · 5★ · 2 Fork</sub></dt>
    <dd>多文件 LaTeX 可视化编辑与本机 PDF 编译（修复导入转义、XeLaTeX 路径限制及回归）。 <sub>PR <a href="https://github.com/Escap1ng/VisualLaTeX/pull/1" title="修复 LaTeX 导入数据丢失与 HTML 注入，补充回归测试">#1</a> <a href="https://github.com/Escap1ng/VisualLaTeX/pull/2" title="扩展可视化编辑、多文件工作区及 LaTeX / PostScript PDF 编译">#2</a> <a href="https://github.com/Escap1ng/VisualLaTeX/pull/3" title="Fix Studio editing, project import, and compilation regressions">#3</a> <a href="https://github.com/Escap1ng/VisualLaTeX/pull/4" title="修复 XeLaTeX 在严格读取模式下拒绝主文件路径的问题">#4</a></sub></dd>
    <dt><a href="https://github.com/InfiniteScope/Keep-Vibe-Brot-Away"><strong><code>InfiniteScope/<wbr>Keep-Vibe-Brot-Away</code></strong></a> · <sub>贡献者 · 已核验 4 个合并 PR · Rust · 3★ · 1 Fork</sub></dt>
    <dd>把 Coding Agent 回合聚合成工作单元与证据洞察（实现 WorkUnit/Insight 切片及文档边界）。 <sub>PR <a href="https://github.com/InfiniteScope/Keep-Vibe-Brot-Away/pull/2" title="修复事件链路与发布一致性">#2</a> <a href="https://github.com/InfiniteScope/Keep-Vibe-Brot-Away/pull/5" title="实现 WorkUnit 聚合与证据化 Insight 纵向切片">#5</a> <a href="https://github.com/InfiniteScope/Keep-Vibe-Brot-Away/pull/6" title="修复认知快照持久化与 Insight 展示一致性">#6</a> <a href="https://github.com/InfiniteScope/Keep-Vibe-Brot-Away/pull/7" title="重构项目文档并明确当前能力边界">#7</a></sub></dd>
  </dl>
</details>
<!-- END:projects -->

<!-- BEGIN:more -->
<p><code>other/</code> · <a href="https://github.com/nisconder/npm-safe-forDSH">npm-safe-forDSH</a> · <a href="https://github.com/nisconder/git-auto-updater">git-auto-updater</a> · <a href="https://github.com/nisconder/jcli-toolkit">jcli-toolkit</a> · <a href="https://github.com/nisconder/8086-step-lab">8086-step-lab</a></p>
<!-- END:more -->

<!-- BEGIN:colophon -->
<p><code>telemetry/</code> — 公开统计与近一年活动</p>
<!-- END:colophon -->

<!-- BEGIN:stats -->
<p><sub>公开仓库 20 · 自有非 Fork 47★ / 1 Fork · 关注者 5 · <a href="https://github.com/nisconder?tab=overview">近一年 808 次贡献</a> · 2026&#8209;12&#8209;11</sub></p>
<!-- END:stats -->

<!-- BEGIN:activity -->
<a href="https://github.com/nisconder?tab=overview">
<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="assets/activity-mobile-light.svg?v=54b852c7c3">
  <source media="(max-width: 640px)" srcset="assets/activity-mobile-dark.svg?v=f5a85088a5">
  <source media="(prefers-color-scheme: light)" srcset="assets/activity-light.svg?v=47d73d37d0">
  <img src="assets/activity-dark.svg?v=d7acac1c54" width="100%" alt="近一年 808 次贡献；数据日期 2026-12-11。">
</picture>
</a>
<!-- END:activity -->

<!-- BEGIN:footer -->
<sub>常用语言：JavaScript · TypeScript · Python · C# · Java。每 6 小时同步一次 GitHub 公开数据；Stars / Forks 仅计自有非 Fork 仓库。</sub>
<!-- END:footer -->
