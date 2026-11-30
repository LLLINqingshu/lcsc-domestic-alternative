"""国产元器件厂牌判定。

这是**检索辅助**，不是原产地结论。同一品牌不同料号可能来自不同晶圆厂，
车规/工业客户审核请以原厂声明与批次数据为准。欢迎 PR 补充厂牌。
"""

from __future__ import annotations

# 已收录的国产品牌写法（大写比对）。命中即标记 [国产]。
CN_BRANDS = {
    # 模拟 / 电源
    "SILERGY", "SY", "SGMC", "SGMICRO", "3PEAK", "SOUTHCHIP", "SOUTHSEMI",
    "INJOINIC", "XL", "XLSEMI", "CN", "CONSONANCE", "BP", "BPS", "CHIPOWN",
    "BL", "BELLING", "FM", "FMSEMI", "JSMICRO", "TECH PUBLIC",
    # 分立 / 保护 / 通用 / 阻容
    "UMW", "MSKSEMI", "JSMSEMI", "HGSEMI", "FOSAN", "SLKOR", "MDD", "CJ",
    "CHANGJIANG", "NCE", "NCEPOWER", "TWT", "UNIROYAL", "UNI-ROYAL", "FH",
    "FENGHUA", "CJT", "CJTCHIP",
    # MCU / 存储 / 无线
    "WCH", "GD", "GIGADEVICE", "HDSC", "HDSCSEMI", "REALTEK",
    "ROCKCHIP", "ALLWINNER", "ESPRESSIF", "ESP", "NATION", "FMSC",
    # 传感 / 计量 / 温度
    "QST", "MIRAMEMS", "SINOWEALTH", "SINO", "GN SEMIC", "LUMISSIL",
    # 厂商全名常见写法
    "SHANGHAI BELLING", "NANJING INJOINIC", "WUXI NCE POWER",
}

# 明显非国产的对照厂牌，用于示例与测试（不作为完整清单）
NON_CN_BRANDS = {
    "TI", "ADI", "MAXIM", "MICROCHIP", "ST", "NXP", "INFINEON", "DIODES",
    "ON", "ONSEMI", "RENESAS", "TOSHIBA", "MURATA", "TDK", "VISHAY",
}


def is_cn_brand(brand: str | None) -> bool:
    """按厂牌名判断是否国产品牌。

    规则：
    1. 空值返回 False；
    2. 精确命中 CN_BRANDS 返回 True；
    3. 以已知国产厂牌前缀开头也返回 True（应对 "UMW(友台)" 这类带后缀写法）。

    Args:
        brand: 厂牌名，大小写不敏感。

    Returns:
        是否识别为国产品牌。
    """
    if not brand:
        return False
    b = brand.strip().upper()
    if b in CN_BRANDS:
        return True
    prefixes = ("UMW", "MSK", "JSM", "HGSEMI", "SLKOR", "FOSAN", "SILERGY", "SGMC")
    return any(b.startswith(p) for p in prefixes)


def is_known_foreign(brand: str | None) -> bool:
    """是否命中"明确非国产"清单。仅用于提示，不参与国产化率计算。"""
    if not brand:
        return False
    return brand.strip().upper() in NON_CN_BRANDS
