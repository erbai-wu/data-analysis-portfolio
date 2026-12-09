# data-analysis-portfolio
吴屿然的数据分析与可视化作品集

- [新版作品集](https://erbai-wu.github.io/data-analysis-portfolio/)
- [旧版作品集存档（2026-09-07）](https://erbai-wu.github.io/data-analysis-portfolio/archive/2026-09-07/)

新版入口为根目录 `index.html`，包含封面、六个独立模块及研报页内分页。样式、脚本和图表图片已内嵌在页面中。

旧版存档位于 `archive/2026-09-07/`，完整保留替换前的页面和图片，来自提交 `d0f506f61bbe6286d78949b2ac4b4aaf9d44c48f`。存档不随新版更新覆盖。

## 封面字体

封面标题使用站酷快乐体（ZCOOL KuaiLe，OFL 授权），通过 `assets/fonts/zcool-kuaile-sub*.woff2` 内嵌，只包含标题用到的字符（约 1.9KB）。

- 改标题文案后运行 `python tools/subset_headline.py` 重新生成子集，并按输出更新 `index.html` 中 `@font-face` 的 `unicode-range`。
- 切回站酷庆科黄油体：`python tools/subset_headline.py huangyou`，再把 `@font-face` 的 `src` 改成 `zcool-huangyou-sub*.woff2`。
