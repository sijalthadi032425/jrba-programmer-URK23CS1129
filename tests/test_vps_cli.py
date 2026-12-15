import json

import vps


# AI-assisted (Google Antigravity), checked by me
def test_load_bookings_valid_and_rejected_lines():
    hub, rejected = vps.load_bookings("data/bookings.csv")

    assert len(hub) == 11
    assert len(rejected) == 7
    assert [entry["line"] for entry in rejected] == [5, 9, 10, 12, 13, 18, 20]
    assert hub.find("VPS1003").sender == "Arul Pharma"
    assert hub.find("VPS1011").weight_kg == 9.1


def test_summary_command_exact_output(capsys):
    exit_code = vps.main(["summary", "data/bookings.csv"])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.err == ""
    assert captured.out.splitlines() == [
        "Valid bookings: 11",
        "Rejected rows: 7",
        "Total charge: Rs 2085",
        "By service: express=4, fragile=3, standard=4",
    ]


# AI-assisted (Google Antigravity), checked by me
def test_export_command_creates_folder_and_writes_json(tmp_path, capsys):
    out_file = tmp_path / "nested" / "report.json"
    exit_code = vps.main(["export", "data/bookings.csv", str(out_file)])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert out_file.exists()
    assert captured.out.strip() == f"Wrote {out_file} (11 parcels)"

    data = json.loads(out_file.read_text(encoding="utf-8"))
    assert data["valid_count"] == 11
    assert len(data["rejected"]) == 7
    assert [r["line"] for r in data["rejected"]] == [5, 9, 10, 12, 13, 18, 20]
    assert data["total_charge"] == 2085
    assert len(data["parcels"]) == 11
    assert data["parcels"][0] == {
        "parcel_id": "VPS1001",
        "sender": "Sri Ganesh Stores",
        "destination": "Madurai",
        "service": "standard",
        "weight_kg": 2.5,
        "charge": 100,
    }
    assert data["parcels"][2]["sender"] == "Arul Pharma"


def test_route_command_found_and_unreachable(capsys):
    code_found = vps.main(["route", "Tiruchirappalli", "Madurai"])
    out_found = capsys.readouterr()
    assert code_found == 0
    assert out_found.err == ""
    assert out_found.out.strip() == "Tiruchirappalli -> Dindigul -> Madurai (165 km)"

    code_none = vps.main(["route", "Tiruchirappalli", "Rameswaram"])
    out_none = capsys.readouterr()
    assert code_none == 0
    assert out_none.err == ""
    assert out_none.out.strip() == "No route from Tiruchirappalli to Rameswaram"


def test_route_command_custom_roads_option(tmp_path, capsys):
    roads_file = tmp_path / "custom_roads.csv"
    roads_file.write_text("from,to,km\nTownA,TownB,42\n", encoding="utf-8")

    exit_code = vps.main(["route", "TownA", "TownB", "--roads", str(roads_file)])
    captured = capsys.readouterr()
    assert exit_code == 0
    assert captured.out.strip() == "TownA -> TownB (42 km)"


def test_cli_errors_to_stderr_without_traceback(capsys):
    code_town = vps.main(["route", "Trichy", "Madurai"])
    err_town = capsys.readouterr()
    assert code_town == 1
    assert err_town.out == ""
    assert err_town.err.strip() == "Error: Unknown town: Trichy"
    assert "Traceback" not in err_town.err

    code_missing = vps.main(["summary", "missing.csv"])
    err_missing = capsys.readouterr()
    assert code_missing == 1
    assert err_missing.out == ""
    assert err_missing.err.strip() == "Error: file not found: missing.csv"
    assert "Traceback" not in err_missing.err

    code_export_missing = vps.main(["export", "missing.csv", "out/x.json"])
    err_export_missing = capsys.readouterr()
    assert code_export_missing == 1
    assert err_export_missing.err.strip() == "Error: file not found: missing.csv"

    code_roads_missing = vps.main(["route", "A", "B", "--roads", "missing_roads.csv"])
    err_roads_missing = capsys.readouterr()
    assert code_roads_missing == 1
    assert err_roads_missing.err.strip() == "Error: file not found: missing_roads.csv"
