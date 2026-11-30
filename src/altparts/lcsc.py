"""立创商城（wmsc.lcsc.com）公开接口客户端。

免登录、免 API Key。注意两点：
1. 走的是立创**全球站**，价格是美元、库存是全球零售库存，不是嘉立创贴片仓库存；
2. 中文站 szlcsc.com 在 WAF 后面无法程序化访问，人民币价请到站上或下单助手核对。

请自觉控制请求频率（默认请求间隔 ≥ 0.5 s），这是对公共服务的礼貌，也能避免被限流。
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request

from .models import AltPart, Part, PartDetail

BASE = "https://wmsc.lcsc.com"
UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)
HEADERS = {
    "accept": "application/json, text/plain, */*",
    "content-type": "application/json;charset=UTF-8",
    "origin": "https://www.lcsc.com",
    "referer": "https://www.lcsc.com/",
    "user-agent": UA,
}


class LcscError(RuntimeError):
    """接口返回异常或网络失败。"""


class LcscClient:
    """最小可用的立创商城查询客户端。

    Args:
        timeout: 单次请求超时（秒）。
        min_interval: 两次请求之间的最小间隔（秒），用于自我限流。
    """

    def __init__(self, timeout: int = 20, min_interval: float = 0.5) -> None:
        self.timeout = timeout
        self.min_interval = min_interval
        self._last = 0.0

    # ---------- 底层 ----------
    def _throttle(self) -> None:
        gap = time.time() - self._last
        if gap < self.min_interval:
            time.sleep(self.min_interval - gap)
        self._last = time.time()

    def _request(self, url: str, body: dict | None = None, params: dict | None = None) -> dict:
        if params:
            url = f"{url}?{urllib.parse.urlencode(params)}"
        data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None
        req = urllib.request.Request(
            url, data=data, headers=HEADERS, method="POST" if body is not None else "GET"
        )
        self._throttle()
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
        except urllib.error.URLError as exc:  # 网络层
            raise LcscError(f"网络请求失败：{exc}") from exc
        except json.JSONDecodeError as exc:
            raise LcscError("接口返回不是合法 JSON，可能被限流或页面结构变了") from exc

        if not payload.get("ok", True) and payload.get("code") not in (200, "200"):
            raise LcscError(f"接口返回异常：{payload.get('msg')}")
        result = payload.get("result") or {}
        if not isinstance(result, dict):
            raise LcscError("接口返回结构异常：result 不是对象")
        return result

    # ---------- 业务 ----------
    def search(self, keyword: str, limit: int = 12) -> tuple[int, list[Part]]:
        """按型号关键词搜索。

        Args:
            keyword: 型号或关键词，如 ``AMS1117-3.3``。
            limit: 返回条数上限。

        Returns:
            ``(总命中数, 结果列表)``。
        """
        keyword = (keyword or "").strip()
        if not keyword:
            raise LcscError("关键词不能为空")
        body = {"keyword": keyword, "currentPage": 1, "pageSize": max(1, min(limit, 50))}
        result = self._request(f"{BASE}/ftps/wm/product/query/list", body=body)
        rows = result.get("dataList") or []
        parts = [self._to_part(r) for r in rows if isinstance(r, dict)]
        return int(result.get("totalRow") or len(parts)), parts

    def detail(self, code: str) -> PartDetail:
        """按 C 编号查详情（含参数与官方替代料）。"""
        code = (code or "").strip().upper()
        if not (code.startswith("C") and code[1:].isdigit()):
            raise LcscError(f"商品编号格式应为 C 开头数字（如 C6186），收到：{code}")
        result = self._request(f"{BASE}/ftps/wm/product/detail", params={"productCode": code})
        if not result:
            raise LcscError(f"未找到编号 {code}")

        params: dict[str, str] = {}
        for item in result.get("paramVOList") or []:
            if not isinstance(item, dict):
                continue
            name = item.get("paramNameEn") or item.get("paramName")
            value = item.get("paramValueEn")
            if value is None:
                value = item.get("paramValue")
            if name and value not in (None, ""):
                params[str(name)] = str(value)

        alts = []
        for a in result.get("alternatePartList") or []:
            if isinstance(a, dict):
                alts.append(
                    AltPart(
                        code=str(a.get("productCode") or a.get("code") or ""),
                        model=str(a.get("productModel") or a.get("model") or ""),
                        brand=str(a.get("brandNameEn") or a.get("brandName") or ""),
                        remark=str(a.get("replaceRemark") or ""),
                    )
                )

        datasheet = result.get("pdfUrl") or result.get("pdfLinkUrl") or ""
        if datasheet.startswith("//"):
            datasheet = "https:" + datasheet

        part = self._to_part(result)
        return PartDetail(
            code=part.code,
            model=part.model,
            brand=part.brand,
            package=part.package,
            stock=part.stock,
            params=params,
            alternates=alts,
            datasheet=datasheet,
        )

    # ---------- 内部 ----------
    @staticmethod
    def _to_part(raw: dict) -> Part:
        price = None
        tiers = raw.get("productPriceList") or []
        if tiers and isinstance(tiers[0], dict):
            try:
                price = float(tiers[0].get("currencyPrice") or tiers[0].get("productPrice"))
            except (TypeError, ValueError):
                price = None
        return Part(
            code=str(raw.get("productCode") or ""),
            model=str(raw.get("productModel") or ""),
            brand=str(raw.get("brandNameEn") or raw.get("brandName") or ""),
            package=str(raw.get("encapStandard") or ""),
            stock=int(raw.get("stockNumber") or 0),
            moq=int(raw.get("minBuyNumber") or 0),
            price_usd=price,
        )
