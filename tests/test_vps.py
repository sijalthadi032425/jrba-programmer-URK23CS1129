import pytest

import algorithms
import billing
import models
import vps


def test_binary_search_finds_item():
    assert algorithms.binary_search([3, 8, 15, 21], 15) == 2


def test_standard_parcel_charge():
    p = models.make_parcel("VPS1001", "Sri Ganesh Stores", "Madurai", 2.5, "standard")
    assert p.charge() == 100


def test_round_up_kg_rounds_up():
    assert billing.round_up_kg(2.3) == 3


def test_summary_command(capsys):
    assert vps.main(["summary", "data/bookings.csv"]) == 0
    assert "Valid bookings: 11" in capsys.readouterr().out


# ---- my own tests below ----


def test_round_up_kg_minimum_and_exact_values():
    assert billing.round_up_kg(2.3) == 3
    assert billing.round_up_kg(0.2) == 1
    assert billing.round_up_kg(4) == 4


def test_chargeable_weight_uses_higher_weight():
    assert billing.chargeable_weight(2, 40, 30, 20) == 5
    assert billing.chargeable_weight(7.2, 10, 10, 10) == 8


def test_parse_amount_handles_commas_and_spaces():
    assert billing.parse_amount("Rs 1,250") == 1250
    assert billing.parse_amount(" 980 ") == 980


def test_discount_percent_inclusive_thresholds():
    assert billing.discount_percent(4999) == 0
    assert billing.discount_percent(5000) == 5
    assert billing.discount_percent(19999) == 5
    assert billing.discount_percent(20000) == 10


def test_add_line_starts_new_list_when_lines_omitted():
    first = billing.add_line("Parcel VPS1001", 100)
    second = billing.add_line("Parcel VPS1002", 90)
    assert first == [{"description": "Parcel VPS1001", "amount": 100}]
    assert second == [{"description": "Parcel VPS1002", "amount": 90}]


def test_invoice_total_includes_all_lines():
    assert billing.invoice_total([{"amount": 3000}, {"amount": 2500}]) == {
        "subtotal": 5500,
        "discount": 275,
        "gst": 940,
        "total": 6165,
    }
    assert billing.invoice_total([{"amount": 4000}]) == {
        "subtotal": 4000,
        "discount": 0,
        "gst": 720,
        "total": 4720,
    }
    assert billing.invoice_total([]) == {
        "subtotal": 0,
        "discount": 0,
        "gst": 0,
        "total": 0,
    }


# AI-assisted (Google Antigravity), checked by me
def test_billing_parse_invalid_and_add_line_appends_to_given_list():
    with pytest.raises(ValueError):
        billing.parse_amount("Rs abc")

    existing = billing.add_line("Parcel VPS1001", 100)
    updated = billing.add_line("Parcel VPS1002", 90, lines=existing)
    assert len(updated) == 2
    assert updated is existing


def test_algorithms_shortest_route_unknown_end_and_top_k_single():
    graph = algorithms.build_graph([("Tiruchirappalli", "Dindigul", 100)])
    assert algorithms.shortest_route(graph, "Tiruchirappalli", "Tiruchirappalli") == (
        0,
        ["Tiruchirappalli"],
    )
    with pytest.raises(ValueError, match="Unknown town: Salem"):
        algorithms.shortest_route(graph, "Tiruchirappalli", "Salem")
    assert algorithms.top_k_heaviest([("VPS1002", 5), ("VPS1001", 5)], 1) == ["VPS1001"]


def test_models_fragile_and_delivered_return_error():
    parcel = models.make_parcel("VPS1010", "Kaveri Textiles", "Karur", 1.2, "fragile")
    assert parcel.charge() == 105
    parcel.advance()
    parcel.advance()
    parcel.advance()
    with pytest.raises(models.InvalidStatusError):
        parcel.mark_returned()


def test_vps_export_subset_with_tmp_path(tmp_path, capsys):
    csv_file = tmp_path / "mini.csv"
    csv_file.write_text(
        "parcel_id,sender,destination,weight_kg,service\n"
        "VPS2001,Alpha Traders,Madurai,2,standard\n"
        "VPS2002,Beta Books,Karur,bad,express\n",
        encoding="utf-8",
    )
    out_file = tmp_path / "out" / "mini.json"
    assert vps.main(["export", str(csv_file), str(out_file)]) == 0
    assert "Wrote" in capsys.readouterr().out
    assert out_file.exists()


def test_vps_route_missing_town_error_to_stderr(capsys):
    code = vps.main(["route", "Trichy", "Madurai"])
    captured = capsys.readouterr()
    assert code == 1
    assert "Error: Unknown town: Trichy" in captured.err
