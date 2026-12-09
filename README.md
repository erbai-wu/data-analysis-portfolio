# data-analysis-portfolio
吴屿然的数据分析与可视化作品集

- [新版作品集](https://erbai-wu.github.io/data-analysis-portfolio/)
- [旧版作品集存档（2026-09-07）](https://erbai-wu.github.io/data-analysis-portfolio/archive/2026-09-07/)

新版入口为根目录 `index.html`，包含封面、六个独立模块及研报页内分页。样式、脚本和图表图片已内嵌在页面中。

旧版存档位于 `archive/2026-09-07/`，完整保留替换前的页面和图片，来自提交 `d0f506f61bbe6286d78949b2ac4b4aaf9d44c48f`。存档不随新版更新覆盖。

## 封面字体

封面标题使用 Noto Sans SC 900（OFL 授权），通过 `assets/fonts/noto-sc-900-sub*.woff2` 内嵌，只包含标题用到的字符（约 2.9KB）。

- 改标题文案后运行 `python tools/subset_headline.py noto900` 重新生成子集，并按输出更新 `index.html` 中 `@font-face` 的 `unicode-range`。
- 备选（子集已随仓库保留，换 `src` 与 `font-weight` 即可切换）：
  - `python tools/subset_headline.py kuaile` → 站酷快乐体，手写感圆体，`font-weight:400`
  - `python tools/subset_headline.py huangyou` → 站酷庆科黄油体，圆角粗黑，`font-weight:400`
