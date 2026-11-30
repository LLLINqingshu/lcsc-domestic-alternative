# Changelog

本项目遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/) 与 [语义化版本](https://semver.org/lang/zh-CN/)。

## [Unreleased]

### Added
- 四个子命令支持 `--json`，便于管道与 CI 集成（可用国产化率做流水线红线）
- `docs/faq.md`：价格口径、`[ -- ]` 含义、接口失效排查、商业使用边界
- `.github/ISSUE_TEMPLATE/`：bug 与功能建议模板（bug 模板强制自查"口径差异"类误报）

### Changed
- `README` 用法章节重排，补充 `--json` 与 CI 红线示例

### Planned
- 华秋 / 京东元器件数据源适配器
- BOM 报告导出 Markdown / Excel
- 封装一致性自动比对
- 嘉立创 EDA 联动

## [0.1.0] - 2026-12-01

### Added
- `altparts search`：按型号关键词搜索立创商城，标注国产厂牌、库存、封装、起订量、单价
- `altparts alt`：按 C 编号查询官方替代料与关键参数
- `altparts bom`：读取 BOM CSV，输出项数法与成本加权法双口径国产化率
- `altparts bom --live`：对非国产行实时查询国产替代候选
- `altparts brands`：查看内置 60 个国产厂牌库
- `docs/verification-checklist.md`：原厂件国产化换件六维核验清单（含最小系统对照板验证流程）
- 12 个单元测试，覆盖厂牌判定与 BOM 解析（纯离线，CI 秒过）

### Notes
- 数据源为立创商城公开接口，免登录、免 API Key
- 价格为全球站美元零售价，库存为全球零售库存，非嘉立创 SMT 仓
