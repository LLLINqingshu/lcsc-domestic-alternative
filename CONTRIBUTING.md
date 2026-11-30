# 贡献指南

感谢愿意补全这个工具。这个项目的价值主要靠两件事累积：**厂牌库的广度**和**核验清单的实用度**。

## 开发环境

```bash
git clone https://github.com/LLLINqingshu/lcsc-domestic-alternative.git
cd lcsc-domestic-alternative
pip install -e ".[dev]"
pytest
```

## 代码约定

- 只用标准库，**不引入第三方运行时依赖**。`urllib` 够用，加 `requests` 会让"零依赖"这个卖点失效。
- 网络与判定分离：`lcsc.py` 负责联网，`bom.py` / `brands.py` 必须保持纯函数、可离线测试。
- 新增数据源请实现独立模块（如 `hqchip.py`），暴露与 `LcscClient` 相同的接口，不要在 `cli.py` 里写分支。
- 行宽 100，提交前跑 `ruff check .`。

## 补充国产厂牌（最常见的 PR）

编辑 `src/altparts/brands.py` 的 `CN_BRANDS`，加一行：

```python
"新厂牌名",   # 中文名 / 主营品类 / 官网或立创店铺链接
```

要求：

1. 大写，与立创商城 `brandNameEn` 字段一致（不确定就先在站上搜一下）；
2. 确实是中国大陆厂商。代理商、贸易商、贴牌商**不要**加；
3. PR 描述里附证据链接（官网 About、立创品牌页、原厂声明任一即可）。

## 修正核验清单

`docs/verification-checklist.md` 的条目要能落地执行。如果你在产线上发现某条判据太模糊、或者漏了某个必查项，直接改，并在 PR 里说明你遇到的具体案例——**有案例的修改优先合并**。

## 提交信息

采用 Conventional Commits：

```
feat(brands): 补充 12 个阻容类国产厂牌
fix(lcsc): 修正封装字段在部分品类为空时的解析
docs(checklist): 补充散热焊盘核对项
```

## Issue

- **接口失效**：请附上 `altparts --version`、报错全文、以及出问题的型号；
- **数据错误**：附立创商品编号，方便复核；
- **功能建议**：先说明使用场景，再说希望的行为。

## 免责

提交代码即表示同意以 MIT 协议发布。
