"""BOM 读取与国产化率计算。

两种口径并列，避免单一指标误导：

* **项数法**：国产行数 / 总行数。反映"还有多少个位置依赖进口"。
* **成本加权法**：国产金额 / 总金额。反映"钱实际流向了谁"。

两个数字常常不一样：进口的往往是一颗贵的主控，国产的是一堆便宜的阻容。
只报项数法会把风险说小，只报成本法会把工作量说小。
"""

from __future__ import annotations

import csv
from pathlib import Path

from .brands import is_cn_brand, is_known_foreign
from .models import BomLine

REQUIRED_COLUMNS = ("ref", "qty", "mpn")


class BomError(ValueError):
    """BOM 文件格式不正确。"""


def read_bom(path: str | Path) -> list[BomLine]:
    """读取 BOM CSV。

    必需列：``ref`` / ``qty`` / ``mpn``；可选列：``brand`` / ``unit_price_cny`` / ``note``。

    Args:
        path: CSV 文件路径（UTF-8，允许 BOM 头）。

    Returns:
        BOM 行列表。

    Raises:
        BomError: 缺列、缺表头或行内容非法。
    """
    p = Path(path)
    if not p.exists():
        raise BomError(f"文件不存在：{p}")

    with p.open("r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        if not reader.fieldnames:
            raise BomError("BOM 为空或缺少表头")
        fields = {name.strip().lower() for name in reader.fieldnames}
        missing = [c for c in REQUIRED_COLUMNS if c not in fields]
        if missing:
            raise BomError(f"缺少必需列：{', '.join(missing)}（需要 ref/qty/mpn）")

        lines: list[BomLine] = []
        for i, row in enumerate(reader, start=2):
            row = {(k or "").strip().lower(): (v or "").strip() for k, v in row.items()}
            if not any(row.values()):
                continue
            try:
                qty = int(float(row.get("qty") or 0))
            except ValueError as exc:
                raise BomError(f"第 {i} 行 qty 不是数字：{row.get('qty')!r}") from exc
            try:
                price = float(row.get("unit_price_cny") or 0)
            except ValueError as exc:
                raise BomError(f"第 {i} 行 unit_price_cny 不是数字：{row.get('unit_price_cny')!r}") from exc
            if qty <= 0:
                raise BomError(f"第 {i} 行 qty 必须为正整数")
            lines.append(
                BomLine(
                    ref=row.get("ref", ""),
                    qty=qty,
                    mpn=row.get("mpn", ""),
                    brand=row.get("brand", ""),
                    price_cny=price,
                    note=row.get("note", ""),
                )
            )
    if not lines:
        raise BomError("BOM 中没有有效行")
    return lines


def analyze(lines: list[BomLine]) -> dict:
    """计算国产化率。

    Args:
        lines: BOM 行。

    Returns:
        含 ``total_lines`` / ``cn_lines`` / ``item_rate`` / ``total_cost`` /
        ``cn_cost`` / ``cost_rate`` / ``cn`` / ``foreign`` / ``unknown`` 的字典。
    """
    total = len(lines)
    cn = [l for l in lines if is_cn_brand(l.brand)]
    foreign = [l for l in lines if is_known_foreign(l.brand)]
    unknown = [l for l in lines if l not in cn and l not in foreign]

    total_cost = sum(l.amount for l in lines)
    cn_cost = sum(l.amount for l in cn)
    item_rate = len(cn) / total if total else 0.0
    cost_rate = cn_cost / total_cost if total_cost else 0.0

    return {
        "total_lines": total,
        "cn_lines": len(cn),
        "item_rate": item_rate,
        "total_cost": total_cost,
        "cn_cost": cn_cost,
        "cost_rate": cost_rate,
        "cn": cn,
        "foreign": foreign,
        "unknown": unknown,
    }
