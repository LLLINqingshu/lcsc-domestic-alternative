"""altparts —— 立创商城（嘉立创旗下）元器件查询与国产替代料核验工具包。"""

from .brands import CN_BRANDS, is_cn_brand
from .lcsc import LcscClient, LcscError

__version__ = "0.1.0"

__all__ = ["CN_BRANDS", "LcscClient", "LcscError", "__version__", "is_cn_brand"]
