"""终端与 Markdown 报表渲染。"""

from __future__ import annotations

from .brands import is_cn_brand
from .models import AltPart, Part, PartDetail


def _flag(brand: str) -> str:
    return "[国产]" if is_cn_brand(brand) else "[ -- ]"


def parts_table(total: int, parts: list[Part], keyword: str) -> str:
    """搜索结果表格。"""
    head = (
        f"\n关键词「{keyword}」　命中 {total} 条，显示 {len(parts)} 条\n"
    )
    rows = [
        f"{'编号':<11}{'国产':<7}{'型号':<24}{'品牌':<24}{'封装':<13}{'库存':>9}{'起订':>6}{'单价$':>8}",
        "-" * 106,
    ]
    for p in parts:
        price = "-" if p.price_usd is None else f"{p.price_usd:g}"
        rows.append(
            f"{p.code:<11}{_flag(p.brand):<7}"
            f"{p.model[:22]:<24}{p.brand[:22]:<24}{p.package[:11]:<13}"
            f"{p.stock:>9}{p.moq:>6}{price:>8}"
        )
    return head + "\n".join(rows)


def detail_block(detail: PartDetail) -> str:
    """详情：参数 + 官方替代料。"""
    out = [
        "",
        (
            f"目标件：{detail.code}  {detail.model}  [{detail.brand}]  "
            f"{detail.package}  库存 {detail.stock}"
        ),
    ]
    if detail.params:
        out.append("\n关键参数：")
        for k, v in list(detail.params.items())[:10]:
            out.append(f"  - {k}: {v}")

    out.append(f"\n官方替代料（{len(detail.alternates)} 条）：")
    if not detail.alternates:
        out.append("  无")
    for a in detail.alternates:
        out.append(f"  {_flag(a.brand)} {a.code:<11}{a.model[:24]:<26}{a.brand[:22]}")
        if a.remark:
            out.append(f"        备注：{a.remark}")

    out.append("\n注：官方替代料只代表可替代关系，封装/电气/温度/认证仍需逐项核验。")
    out.append("    核验清单见 docs/verification-checklist.md")
    return "\n".join(out)


def bom_report(result: dict, lines) -> str:
    """BOM 国产化率报表（Markdown）。"""
    out = [
        "",
        "## BOM 国产化率",
        "",
        "| 口径 | 结果 | 说明 |",
        "| --- | --- | --- |",
        (
            f"| 项数法 | {result['cn_lines']}/{result['total_lines']} = "
            f"{result['item_rate']:.1%} | 还有多少位置依赖进口 |"
        ),
        (
            f"| 成本加权法 | {result['cn_cost']:.2f}/{result['total_cost']:.2f} 元 = "
            f"{result['cost_rate']:.1%} | 钱实际流向了谁 |"
        ),
        "",
        "| 位号 | 数量 | 型号 | 厂牌 | 单价(元) | 金额 | 判定 |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for l in lines:
        if is_cn_brand(l.brand):
            judge = "国产"
        elif l in result["unknown"]:
            judge = "待确认"
        else:
            judge = "进口"
        out.append(
            f"| {l.ref} | {l.qty} | {l.mpn} | {l.brand or '-'} | "
            f"{l.price_cny:.2f} | {l.amount:.2f} | {judge} |"
        )

    if result["unknown"]:
        out += [
            "",
            (
                f"> 有 {len(result['unknown'])} 个位号的厂牌未在内置国产库中识别，"
                "已按「待确认」处理且**不计入国产**，这是保守口径。"
            ),
            "> 若确认其为国产，请提交 PR 补充到 `src/altparts/brands.py` 的 `CN_BRANDS`。",
        ]
    return "\n".join(out)


def candidates_block(mpn: str, alts: list[AltPart]) -> str:
    """BOM 行的国产替代候选（--live 模式）。"""
    cn = [a for a in alts if is_cn_brand(a.brand)]
    if not cn:
        return f"  {mpn}: 未找到国产品牌替代料"
    body = "、".join(f"{a.code} {a.model}({a.brand})" for a in cn[:4])
    return f"  {mpn}: {body}"
