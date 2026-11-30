"""命令行入口：altparts {search|alt|bom|brands}。"""

from __future__ import annotations

import argparse
import contextlib
import json
import sys
from dataclasses import asdict, dataclass

from . import __version__
from .bom import BomError, analyze, read_bom
from .brands import CN_BRANDS, is_cn_brand
from .lcsc import LcscClient, LcscError
from .report import bom_report, detail_block, parts_table


def _client() -> LcscClient:
    return LcscClient()


def _emit_json(payload: dict) -> None:
    """统一 JSON 输出，供脚本集成（jq / 管道）。"""
    print(json.dumps(payload, ensure_ascii=False, indent=2))


@dataclass
class _PartOut:
    """搜索结果的可序列化视图（--json）。"""

    code: str
    model: str
    brand: str
    package: str
    stock: int
    moq: int
    price_usd: float | None
    is_cn: bool
    url: str


def cmd_search(args: argparse.Namespace) -> int:
    client = _client()
    total, parts = client.search(args.keyword, limit=max(1, min(args.n * 4, 50)))
    if args.stock:
        parts = [p for p in parts if p.stock > 0]
    if args.cn:
        parts = [p for p in parts if is_cn_brand(p.brand)]
    parts = parts[: args.n]

    if args.json:
        _emit_json(
            {
                "keyword": args.keyword,
                "total": total,
                "returned": len(parts),
                "items": [
                    asdict(
                        _PartOut(
                            code=p.code,
                            model=p.model,
                            brand=p.brand,
                            package=p.package,
                            stock=p.stock,
                            moq=p.moq,
                            price_usd=p.price_usd,
                            is_cn=is_cn_brand(p.brand),
                            url=p.url,
                        )
                    )
                    for p in parts
                ],
            }
        )
        return 0

    if not parts:
        print(f"\n关键词「{args.keyword}」没有符合过滤条件的结果。")
        return 0
    print(parts_table(total, parts, args.keyword))
    if args.cn:
        print("\n注：仅显示已识别的国产品牌；未收录的国产厂牌会被过滤掉。")
    return 0


def cmd_alt(args: argparse.Namespace) -> int:
    detail = _client().detail(args.code)
    if args.json:
        _emit_json(
            {
                "code": detail.code,
                "model": detail.model,
                "brand": detail.brand,
                "package": detail.package,
                "stock": detail.stock,
                "datasheet": detail.datasheet,
                "params": detail.params,
                "alternates": [
                    {**asdict(a), "is_cn": is_cn_brand(a.brand)} for a in detail.alternates
                ],
            }
        )
        return 0
    print(detail_block(detail))
    return 0


def cmd_bom(args: argparse.Namespace) -> int:
    lines = read_bom(args.path)
    result = analyze(lines)

    if args.json:
        _emit_json(
            {
                "summary": {
                    "total_lines": result["total_lines"],
                    "cn_lines": result["cn_lines"],
                    "item_rate": round(result["item_rate"], 4),
                    "total_cost": round(result["total_cost"], 4),
                    "cn_cost": round(result["cn_cost"], 4),
                    "cost_rate": round(result["cost_rate"], 4),
                },
                "lines": [
                    {
                        "ref": l.ref,
                        "qty": l.qty,
                        "mpn": l.mpn,
                        "brand": l.brand,
                        "unit_price_cny": l.price_cny,
                        "amount": round(l.amount, 4),
                        "judge": (
                            "cn"
                            if is_cn_brand(l.brand)
                            else ("unknown" if l in result["unknown"] else "foreign")
                        ),
                    }
                    for l in lines
                ],
            }
        )
        return 0

    print(bom_report(result, lines))

    if args.live:
        print("\n## 国产替代候选（实时查询立创商城）\n")
        client = _client()
        for line in lines:
            if is_cn_brand(line.brand):
                continue
            try:
                _, parts = client.search(line.mpn, limit=20)
                cn = [p for p in parts if is_cn_brand(p.brand)]
                if cn:
                    names = "、".join(f"{p.code} {p.model}({p.brand})" for p in cn[:4])
                    print(f"  {line.mpn}: {names}")
                else:
                    print(f"  {line.mpn}: 未找到国产品牌替代料")
            except LcscError as exc:
                print(f"  {line.mpn}: 查询失败（{exc}）", file=sys.stderr)
    return 0


def cmd_brands(args: argparse.Namespace) -> int:
    if args.json:
        _emit_json({"count": len(CN_BRANDS), "brands": sorted(CN_BRANDS)})
        return 0
    print(f"\n内置国产品牌库（{len(CN_BRANDS)} 个）：")
    names = sorted(CN_BRANDS)
    for i in range(0, len(names), 6):
        print("  " + "  ".join(f"{n:<14}" for n in names[i : i + 6]))
    print("\n这是检索辅助，不是原产地结论。发现遗漏欢迎提 PR。")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="altparts",
        description="立创商城元器件查询与国产替代料核验工具",
    )
    parser.add_argument("--version", action="version", version=f"altparts {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_search = sub.add_parser("search", help="按型号关键词搜索料号")
    p_search.add_argument("keyword", help="型号，如 AMS1117-3.3")
    p_search.add_argument("-n", type=int, default=12, help="显示条数（默认 12）")
    p_search.add_argument("--stock", action="store_true", help="只看有库存的")
    p_search.add_argument("--cn", action="store_true", help="只看已识别的国产品牌")
    p_search.add_argument("--json", action="store_true", help="输出 JSON，便于脚本集成")
    p_search.set_defaults(func=cmd_search)

    p_alt = sub.add_parser("alt", help="查某编号的官方替代料与关键参数")
    p_alt.add_argument("code", help="C 编号，如 C6186")
    p_alt.add_argument("--json", action="store_true", help="输出 JSON")
    p_alt.set_defaults(func=cmd_alt)

    p_bom = sub.add_parser("bom", help="计算 BOM 国产化率")
    p_bom.add_argument("path", help="BOM CSV 路径")
    p_bom.add_argument("--live", action="store_true", help="对进口行实时查询国产替代候选")
    p_bom.add_argument("--json", action="store_true", help="输出 JSON")
    p_bom.set_defaults(func=cmd_bom)

    p_brands = sub.add_parser("brands", help="查看内置国产厂牌库")
    p_brands.add_argument("--json", action="store_true", help="输出 JSON")
    p_brands.set_defaults(func=cmd_brands)

    return parser


def main(argv: list[str] | None = None) -> int:
    with contextlib.suppress(AttributeError, ValueError):
        # 某些终端不支持 reconfigure（如重定向到文件），忽略即可
        sys.stdout.reconfigure(encoding="utf-8")
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except (LcscError, BomError) as exc:
        print(f"出错了：{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
