# 主页维护

- 先读 `data/README.md`。手写文案只改根 README 的标记区间外。展示配置、精选顺序和项目译文分别改 `data/profile-config.json`、`data/featured-projects.json`、`data/project-display.json`。
- 保留公开快照来源和贡献核验。上游项目须有已验证的合并 PR，星标和 Fork 不计入个人统计。不要手填统计数据或修改生成的 SVG。
- 用 Python 3.13 和本地快照运行 `python scripts/update_profile.py` 刷新生成物。用 `python -m unittest discover -s test` 离线验收，包含生成物一致性检查。仅在需要刷新公开数据时运行联网抓取。
