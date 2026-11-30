"""厂牌判定测试（纯逻辑，不联网）。"""

from altparts.brands import is_cn_brand, is_known_foreign


def test_known_domestic_brands():
    for brand in ("UMW", "MSKSEMI", "SILERGY", "ESPRESSIF", "BELLING", "UNIROYAL"):
        assert is_cn_brand(brand), brand


def test_domestic_brand_case_insensitive():
    assert is_cn_brand("umw")
    assert is_cn_brand("SilerGy")
    assert is_cn_brand("  MSKSEMI  ")


def test_foreign_brand_not_domestic():
    assert not is_cn_brand("TI")
    assert not is_cn_brand("ST")
    assert not is_cn_brand("ADI")
    assert is_known_foreign("TI")
    assert is_known_foreign("st")


def test_empty_brand_is_unknown_not_domestic():
    assert not is_cn_brand("")
    assert not is_cn_brand(None)


def test_prefix_match():
    # "UMW(友台)" 这类带后缀写法
    assert is_cn_brand("UMW 友台")
    assert is_cn_brand("HGSEMI 华冠")
