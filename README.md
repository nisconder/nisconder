<!-- BEGIN:hero -->
<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="assets/emergence-mobile-light.svg?v=d9bd9a766e">
  <source media="(max-width: 640px)" srcset="assets/emergence-mobile-dark.svg?v=7036c0c7dd">
  <source media="(prefers-color-scheme: light)" srcset="assets/emergence-light.svg?v=ab05db298d">
  <img src="assets/emergence-dark.svg?v=44ca561040" width="100%" alt="nisconder">
</picture>
<!-- END:hero -->

<!-- BEGIN:portal -->
<blockquote>
  <p>做些能看清现场状态的小工具：查隐形字符、拆 npm 包、看端口谁在听、追编译宏，也写系统实验笔记。<br>
  <a href="https://nisconder.pages.dev/">个人网站</a> · <a href="https://nisconder.pages.dev/software/">软件目录</a> · <a href="https://nisconder.pages.dev/articles/">技术笔记</a> · <a href="https://nisconder.pages.dev/series/ics-8086/">ICS / 8086</a></p>
</blockquote>
<!-- END:portal -->

<!-- BEGIN:online -->
<h3>打开就能试（全在浏览器本地算）</h3>

<table>
  <tbody>
    <tr>
      <td><strong><a href="https://nisconder.github.io/8086-step-lab/?demo=stack-order">8086 Step Lab</a></strong><br><sub><a href="https://nisconder.github.io/8086-step-lab/?demo=stack-order">试用</a> · <a href="https://github.com/nisconder/8086-step-lab">源码</a></sub></td>
      <td>单步执行并回退 16 位汇编，把寄存器、标志位与栈顺序的每步变化摊开看。</td>
    </tr>
    <tr>
      <td><strong><a href="https://nisconder.github.io/paste-xray/">Paste X-Ray</a></strong><br><sub><a href="https://nisconder.github.io/paste-xray/">试用</a> · <a href="https://github.com/nisconder/paste-xray">源码</a></sub></td>
      <td>粘贴一段文本，当场照出零宽字符、双向控制符、异常空白和隐藏 HTML。</td>
    </tr>
    <tr>
      <td><strong><a href="https://nisconder.github.io/pack-receipt/">Pack Receipt</a></strong><br><sub><a href="https://nisconder.github.io/pack-receipt/">试用</a> · <a href="https://github.com/nisconder/pack-receipt">源码</a></sub></td>
      <td>在浏览器里拆开两个 npm tarball，逐文件核对目录树与增删差异。</td>
    </tr>
  </tbody>
</table>
<!-- END:online -->

<!-- BEGIN:projects -->
<h3>本机工具与项目</h3>

<table>
  <tbody>
    <tr>
      <td><strong><a href="https://github.com/nisconder/npm-safe">npm-safe</a></strong><br><sub>TypeScript · 10★ · 1 Fork</sub></td>
      <td>安装 npm 包前先做本地静态与脚本扫描，标出可疑安装钩子、外联与文件行为。 <sub>2026&#8209;12&#8209;10</sub></td>
    </tr>
    <tr>
      <td><strong><a href="https://github.com/nisconder/Bifrost">Bifrost</a></strong><br><sub>C# · 3★</sub></td>
      <td>Windows 本机用 MCP / A2A 连接 Codex 与 Antigravity，互相派工并回收结果。 <sub>2026&#8209;12&#8209;05</sub></td>
    </tr>
    <tr>
      <td><strong><a href="https://github.com/nisconder/portdoc">portdoc</a></strong><br><sub>JavaScript · 4★</sub></td>
      <td>对照 Windows 与 WSL 里的 localhost、IPv4 与 IPv6，查出本机端口究竟由谁监听。 <sub>2026&#8209;12&#8209;01</sub></td>
    </tr>
    <tr>
      <td><strong><a href="https://github.com/nisconder/ccwhy">ccwhy</a></strong><br><sub>JavaScript · 1★</sub></td>
      <td>翻出 C/C++ 头文件在构建数据库里的候选编译参数，对照语言标准与宏定义差异。 <sub>2026&#8209;12&#8209;02</sub></td>
    </tr>
  </tbody>
</table>

<h3>上游修复与协作</h3>

<table>
  <tbody>
    <tr>
      <td><strong><a href="https://github.com/Escap1ng/VisualLaTeX">Escap1ng/<wbr>VisualLaTeX</a></strong><br><sub>贡献者 · 已核验 4 个合并 PR</sub></td>
      <td>多文件 LaTeX 可视化编辑与本机 PDF 编译（修复导入转义、XeLaTeX 路径限制及回归）。 <sub>JavaScript · 5★ · 2 Fork · PR <a href="https://github.com/Escap1ng/VisualLaTeX/pull/1" title="修复 LaTeX 导入数据丢失与 HTML 注入，补充回归测试">#1</a> <a href="https://github.com/Escap1ng/VisualLaTeX/pull/2" title="扩展可视化编辑、多文件工作区及 LaTeX / PostScript PDF 编译">#2</a> <a href="https://github.com/Escap1ng/VisualLaTeX/pull/3" title="Fix Studio editing, project import, and compilation regressions">#3</a> <a href="https://github.com/Escap1ng/VisualLaTeX/pull/4" title="修复 XeLaTeX 在严格读取模式下拒绝主文件路径的问题">#4</a></sub></td>
    </tr>
    <tr>
      <td><strong><a href="https://github.com/InfiniteScope/Keep-Vibe-Brot-Away">InfiniteScope/<wbr>Keep-Vibe-Brot-Away</a></strong><br><sub>贡献者 · 已核验 4 个合并 PR</sub></td>
      <td>把 Coding Agent 回合聚合成工作单元与证据洞察（实现 WorkUnit/Insight 切片及文档边界）。 <sub>Rust · 3★ · 1 Fork · PR <a href="https://github.com/InfiniteScope/Keep-Vibe-Brot-Away/pull/2" title="修复事件链路与发布一致性">#2</a> <a href="https://github.com/InfiniteScope/Keep-Vibe-Brot-Away/pull/5" title="实现 WorkUnit 聚合与证据化 Insight 纵向切片">#5</a> <a href="https://github.com/InfiniteScope/Keep-Vibe-Brot-Away/pull/6" title="修复认知快照持久化与 Insight 展示一致性">#6</a> <a href="https://github.com/InfiniteScope/Keep-Vibe-Brot-Away/pull/7" title="重构项目文档并明确当前能力边界">#7</a></sub></td>
    </tr>
  </tbody>
</table>
<!-- END:projects -->

<!-- BEGIN:more -->
<p><sub>其余公开库：<a href="https://github.com/nisconder/npm-safe-forDSH">npm-safe-forDSH</a> · <a href="https://github.com/nisconder/git-auto-updater">git-auto-updater</a> · <a href="https://github.com/nisconder/jcli-toolkit">jcli-toolkit</a> · <a href="https://github.com/nisconder/8086-step-lab">8086-step-lab</a></sub></p>
<!-- END:more -->

<!-- BEGIN:colophon -->
<h3>近一年活动</h3>
<!-- END:colophon -->

<!-- BEGIN:stats -->
<p><sub>公开仓库 20 · 自有非 Fork 47★ / 1 Fork · 关注者 5 · <a href="https://github.com/nisconder?tab=overview">近一年 808 次贡献</a> · 2026&#8209;12&#8209;11</sub></p>
<!-- END:stats -->

<!-- BEGIN:activity -->
<a href="https://github.com/nisconder?tab=overview">
<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="assets/activity-mobile-light.svg?v=b57d8075e6">
  <source media="(max-width: 640px)" srcset="assets/activity-mobile-dark.svg?v=6fbf7360cb">
  <source media="(prefers-color-scheme: light)" srcset="assets/activity-light.svg?v=635a0b30f7">
  <img src="assets/activity-dark.svg?v=ddb12de670" width="100%" alt="近一年 808 次贡献；数据日期 2026-12-11。">
</picture>
</a>
<!-- END:activity -->

<!-- BEGIN:footer -->
<sub>常用语言：JavaScript · TypeScript · Python · C# · Java。每 6 小时同步一次 GitHub 公开数据；Stars / Forks 仅计自有非 Fork 仓库。</sub>
<!-- END:footer -->
