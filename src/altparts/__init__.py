"""altparts —— 立创商城（嘉立创旗下）元器件查询与国产替代料核验工具包。"""

__version__ = "0.1.0"

from .brands import CN_BRANDS, is_cn_brand  # noqa: F401
from .lcsc import LcscClient, LcscError  # noqa: F401

__all__ = ["CN_BRANDS", "is_cn_brand", "LcscClient", "LcscError", "__version__"]
