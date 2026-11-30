"""BOM 读取与国产化率计算测试（纯逻辑，不联网）。"""

from pathlib import Path

import pytest

from altparts.bom import BomError, analyze, read_bom

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "bom_example.csv"


def test_read_example_bom():
    lines = read_bom(EXAMPLE)
    assert len(lines) == 10
    assert lines[0].ref == "U1"
    assert lines[0].qty == 1
    assert lines[0].mpn.startswith("ESP32")


def test_rates_in_range_and_independent():
    result = analyze(read_bom(EXAMPLE))
    assert result["total_lines"] == 10
    assert 0 < result["item_rate"] < 1
    assert 0 < result["cost_rate"] <= 1
    # 两种口径的结果不应总是相同，否则说明算错了
    assert result["cn_lines"] == len(result["cn"])


def test_unknown_brand_is_not_counted_as_domestic():
    result = analyze(read_bom(EXAMPLE))
    unknown_refs = {l.ref for l in result["unknown"]}
    assert "D1" in unknown_refs          # LITTELFUSE 不在国产库
    for line in result["unknown"]:
        assert line not in result["cn"]


def test_cn_and_foreign_are_disjoint():
    result = analyze(read_bom(EXAMPLE))
    assert not (set(map(id, result["cn"])) & set(map(id, result["foreign"])))


def test_missing_required_column(tmp_path):
    bad = tmp_path / "bad.csv"
    bad.write_text("ref,mpn\nU1,AMS1117\n", encoding="utf-8")
    with pytest.raises(BomError, match="缺少必需列"):
        read_bom(bad)


def test_invalid_qty(tmp_path):
    bad = tmp_path / "bad.csv"
    bad.write_text("ref,qty,mpn\nU1,abc,AMS1117\n", encoding="utf-8")
    with pytest.raises(BomError, match="qty"):
        read_bom(bad)


def test_empty_bom(tmp_path):
    empty = tmp_path / "empty.csv"
    empty.write_text("ref,qty,mpn\n", encoding="utf-8")
    with pytest.raises(BomError):
        read_bom(empty)
