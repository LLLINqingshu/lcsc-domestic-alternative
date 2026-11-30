# lcsc-domestic-alternative

> 原厂件国产化换件的一站式小工具：查料 → 找国产同型号 → 算 BOM 国产化率 → 按清单逐项核验。

[![CI](https://github.com/LLLINqingshu/lcsc-domestic-alternative/actions/workflows/ci.yml/badge.svg)](https://github.com/LLLINqingshu/lcsc-domestic-alternative/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![No API Key](https://img.shields.io/badge/API%20key-not%20required-brightgreen.svg)](#数据来源)

---

## 这个仓库解决什么问题

做硬件国产化替代时，真正耗时的不是"知道要换"，而是三件事反复重做：

1. **找候选**——同一个型号有五六家厂牌在做，谁有货、谁便宜、封装对不对，得一个个翻商城；
2. **算比例**——领导要"国产化率 90%"，但项数法和成本法算出来的数差得很远，说不清就是没算清；
3. **验可行性**——查到能替代就下单，结果封装差 0.2 mm 或者寄存器定义不一样，样板点亮、批量翻车。

这个工具把 1 和 2 变成一条命令，把 3 变成一张不会漏项的清单（[docs/verification-checklist.md](docs/verification-checklist.md)）。

**它不是什么**：不是一个国产替代料数据库。真正的替代关系数据在立创、华秋、Nexar 这些平台手里，本工具只是给公开数据加一层工程化的调用与判定。

## 特性

- **零依赖、零配置**：只用标准库 `urllib`，不需要 API Key，`pip install` 完就能跑；
- **查料**：按型号关键词搜立创商城，自动标注国产品牌、库存、封装、起订量、单价；
- **查替代**：输入 C 编号，输出官方替代料清单 + 关键参数（电压/电流/温度/封装）；
- **算国产化率**：读 BOM CSV，同时给项数法与成本加权法两个口径，未知厂牌按**保守口径**不计入国产；
- **可扩展厂牌库**：内置 60 个常见国产厂牌，漏了提 PR 补一行即可；
- **纯逻辑可测**：BOM 解析与厂牌判定不依赖网络，CI 里跑得飞快。

## 安装

```bash
git clone https://github.com/LLLINqingshu/lcsc-domestic-alternative.git
cd lcsc-domestic-alternative
pip install -e .
```

需要 Python 3.9+。不想安装也可以直接用源码跑：

```bash
PYTHONPATH=src python -m altparts search AMS1117-3.3
```

## 用法

### 1. 查型号，只看国产

```bash
altparts search AMS1117-3.3 --cn
```

```text
关键词「AMS1117-3.3」　命中 41 条，显示 5 条
编号         国产     型号                      品牌                      封装                  库存    起订     单价$
----------------------------------------------------------------------------------------------------------
C5120796   [国产]   AMS1117-3.3V            MSKSEMI                 SOT-89          211640    10   0.054
C347222    [国产]   AMS1117-3.3             UMW                     SOT-223        1011810    10  0.0491
C5205141   [国产]   AMS1117-3.3V            JSMSEMI                 SOT-223         132480    10  0.0543
C20628883  [国产]   AMS1117-3.3             FOSAN                   SOT-89-3L        40640    10  0.0398
C18190088  [国产]   AMS1117-3.3V-JSM        JSMSEMI                 SOT-89           23190    10  0.0552
```

注意 `C5120796` 是 SOT-89、`C347222` 是 SOT-223——**同型号不同封装是换料翻车的第一大原因**，看到 `--cn` 列表别急着选，先对封装。

### 2. 查官方替代料与关键参数

```bash
altparts alt C6186
```

```text
目标件：C6186  AMS1117-3.3  [Advanced Monolithic Systems]  SOT-223  库存 599290

关键参数：
  - Output Voltage: 3.3V
  - Operating Temperature: -40℃~+125℃
  - Output Current: 1A
  - Output Type: Fixed

官方替代料（5 条）：
  [国产] C46614067  MC33269MP-3.3/TR          HGSEMI
  [ -- ] C92517     AZ1117H-3.3TRE1           DIODES
  [国产] C7502470   GN1117-3.3V               GN Semic
  [国产] C55145584  FSL1117-3.3               FOSAN
  [ -- ] C108495    AZ1117IH-3.3TRG1          DIODES
```

`[ -- ]` 表示未在本地国产库中识别，**不等于进口**——库没收录而已，请人工确认后再决定。

### 3. 算 BOM 国产化率

```bash
altparts bom examples/bom_example.csv
```

```text
## BOM 国产化率

| 口径 | 结果 | 说明 |
| --- | --- | --- |
| 项数法 | 6/10 = 60.0% | 还有多少位置依赖进口 |
| 成本加权法 | 16.85/24.90 元 = 67.7% | 钱实际流向了谁 |

| 位号 | 数量 | 型号 | 厂牌 | 单价(元) | 金额 | 判定 |
| --- | --- | --- | --- | --- | --- | --- |
| U1 | 1 | ESP32-C3-MINI-1 | ESPRESSIF | 8.50 | 8.50 | 国产 |
| U4 | 1 | DS18B20 | MAXIM | 6.80 | 6.80 | 进口 |
| U5 | 1 | GX18B20 | SINOWEALTH | 1.90 | 1.90 | 国产 |
...
```

加 `--live` 会对每个非国产行实时查国产替代候选（会发起网络请求，注意频率）。

BOM CSV 格式（必需列 `ref` / `qty` / `mpn`）：

```csv
ref,qty,mpn,brand,unit_price_cny,note
U1,1,ESP32-C3-MINI-1,ESPRESSIF,8.50,主控模组
```

### 4. 脚本集成（`--json`）

四个子命令都支持 `--json`，输出结构化结果，方便接 jq、Excel 或自己的 CI 门禁：

```bash
altparts bom examples/bom_example.csv --json | jq '.summary.cost_rate'
# 0.6767

altparts search AMS1117-3.3 --cn --json | jq -r '.items[] | "\(.code)\t\(.brand)\t\(.package)"'
```

典型用法：在 CI 里给 BOM 设一条红线——国产化率低于阈值就让流水线失败。

```bash
rate=$(altparts bom bom.csv --json | jq '.summary.cost_rate')
awk -v r="$rate" 'BEGIN{exit !(r < 0.9)}' || { echo "国产化率 $rate 低于 90%"; exit 1; }
```

### 5. 查常见问题

遇到"价格为什么是美元""`[ -- ]` 是不是进口""接口报错怎么办"，先看 [docs/faq.md](docs/faq.md)。

### 6. 看内置厂牌库

```bash
altparts brands
```

## 为什么国产化率必须报两个数

只报一个数一定有人不满意，而且都能挑出理：

- **项数法**说"还有 40% 的位置依赖进口"，但它把一颗 6.8 元的进口温度传感器和一颗 0.01 元的国产电阻等权看待；
- **成本加权法**说"钱只有 32% 流向进口"，但它掩盖了"还剩四颗进口料要换"的工作量。

两个数一起给，再配上"待确认"清单，才是能拿去开会的口径。本工具默认把**未识别厂牌按非国产计**——这是保守假设，宁可把国产化率算低，也不要报虚高。

## 数据来源与限制

数据来自立创商城（嘉立创旗下）的公开 JSON 接口，**免登录、免 API Key**。使用时请知悉：

| 项目 | 实际情况 |
| --- | --- |
| 价格 | 立创**全球站**美元零售价，不是人民币价 |
| 库存 | **全球零售库存**，不是嘉立创 SMT 贴片仓库存 |
| 中文站 | `szlcsc.com` 在 WAF 后，程序化访问不通；人民币价请到站上或下单助手核对 |
| 厂牌判定 | 基于内置名单的启发式，**不是原产地结论** |
| 官方替代料 | 只代表"可替代关系"，不代表"可以直接换" |

接口未公开文档，字段随时可能变。如果某天跑不通了，欢迎提 issue 一起修。

## 换料核验清单

查到候选只是开始。任何替代料进 BOM 前必须过六维核验，其中**第六维最容易被忽略**：

| 维度 | 核心问题 | 翻车后果 |
| --- | --- | --- |
| 封装与引脚 | pin-to-pin 是真一致，还是"差不多"？ | 改板，或上电即损坏 |
| 电气参数 | 量程、精度、带宽、噪声在边界上够不够？ | 精度不达标、功耗超标 |
| 温度与降额 | 高温下的参数漂移曲线看过吗？ | 夏天柜内 65 ℃ 时越界 |
| 认证合规 | 认证能沿用吗？ | 整机认证失效 |
| 供货周期 | 有第二货源吗？ | 量产断线 |
| **软件与协议兼容** | 寄存器映射、上电时序、复位门槛一致吗？ | **样板点亮、批量偶发失败** |

完整勾选表见 [docs/verification-checklist.md](docs/verification-checklist.md)，可直接打印贴工位。

## 项目结构

```text
src/altparts/
├── brands.py      # 国产厂牌判定（纯逻辑，可 PR 扩充）
├── models.py      # 数据模型
├── lcsc.py        # 立创商城客户端（自带限流）
├── bom.py         # BOM 解析 + 国产化率计算（纯逻辑）
├── report.py      # 终端与 Markdown 报表
└── cli.py         # 命令行入口
```

设计上把"联网"和"判定"分开：`bom.py` 与 `brands.py` 不碰网络，所以单元测试无需 mock、CI 秒过。

## 路线图

- [x] 型号搜索 + 国产标注
- [x] 官方替代料 + 关键参数
- [x] BOM 国产化率（双口径）
- [x] 六维核验清单
- [ ] 支持华秋 / 京东元器件作为第二数据源（立创缺货时兜底）
- [ ] BOM 批量导出 Markdown / Excel 报告
- [ ] 封装一致性自动比对（从参数表提取封装并比对）
- [ ] 与嘉立创 EDA 联动：选中器件后直接查替代

## 贡献

欢迎 PR，尤其是这几类：

- 补充国产厂牌到 `src/altparts/brands.py`（一行一个，附证据链接更好）
- 修正核验清单里不够实用的条目
- 补数据源适配器（华秋、京东）

开发流程见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 免责声明

本项目仅用于工程检索辅助，所有替代料在量产使用前**必须**完成数据手册核对与实机验证。因直接采用本工具输出导致的器件损坏、批次失效或认证问题，作者不承担责任。

数据版权归立创商城所有，本项目仅做公开接口的工程化调用，请控制请求频率、勿用于商业爬取。

## License

[MIT](LICENSE) © 2026 Jia Zhenning
