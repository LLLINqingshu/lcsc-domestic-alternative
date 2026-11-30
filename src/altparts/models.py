"""数据模型。"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Part:
    """立创商城搜索结果中的一个料号。"""

    code: str                 # C 编号，如 C6186
    model: str                # 型号
    brand: str                # 厂牌
    package: str = ""         # 封装
    stock: int = 0            # 库存（全球零售库存）
    moq: int = 0              # 最小起订
    price_usd: float | None = None   # 首档价（美元）

    @property
    def url(self) -> str:
        return f"https://www.lcsc.com/product-detail/{self.code}.html"


@dataclass
class AltPart:
    """官方替代料条目。"""

    code: str
    model: str
    brand: str = ""
    remark: str = ""

    @property
    def url(self) -> str:
        return f"https://www.lcsc.com/product-detail/{self.code}.html"


@dataclass
class PartDetail:
    """料号详情：参数 + 官方替代料。"""

    code: str
    model: str
    brand: str
    package: str = ""
    stock: int = 0
    params: dict[str, str] = field(default_factory=dict)
    alternates: list[AltPart] = field(default_factory=list)
    datasheet: str = ""


@dataclass
class BomLine:
    """BOM 中的一行。"""

    ref: str
    qty: int
    mpn: str
    brand: str = ""
    price_cny: float = 0.0
    note: str = ""

    @property
    def amount(self) -> float:
        return self.qty * self.price_cny
