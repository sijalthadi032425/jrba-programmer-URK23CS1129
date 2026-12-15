import csv
from pathlib import Path

import pytest

import algorithms


# AI-assisted (Google Antigravity), checked by me
def _load_roads_graph():
    roads_path = Path(__file__).resolve().parent.parent / "data" / "roads.csv"
    with open(roads_path, newline="", encoding="utf-8") as handle:
        rows = [(row["from"], row["to"], int(row["km"])) for row in csv.DictReader(handle)]
    return algorithms.build_graph(rows)


def test_binary_search_found_positions():
    items = [3, 8, 15, 21, 34, 55]
    assert algorithms.binary_search(items, 21) == 3
    assert algorithms.binary_search(items, 3) == 0
    assert algorithms.binary_search(items, 55) == 5


def test_binary_search_missing_and_empty():
    assert algorithms.binary_search([3, 8, 15, 21, 34, 55], 4) == -1
    assert algorithms.binary_search([], 5) == -1
    assert algorithms.binary_search([10], 10) == 0
    assert algorithms.binary_search([10], 5) == -1


def test_merge_sort_preserves_original_and_handles_edge_cases():
    original = [42, 7, 19, 7, 3, 25]
    result = algorithms.merge_sort(original)
    assert result == [3, 7, 7, 19, 25, 42]
    assert original == [42, 7, 19, 7, 3, 25]
    assert algorithms.merge_sort([]) == []
    assert algorithms.merge_sort([99]) == [99]


# AI-assisted (Google Antigravity), checked by me
def test_merge_sort_is_stable_with_key():
    records = [
        ("VPS1003", "Karur"),
        ("VPS1001", "Madurai"),
        ("VPS1002", "Thanjavur"),
        ("VPS1011", "Madurai"),
        ("VPS1005", "Kumbakonam"),
    ]
    snapshot = list(records)
    sorted_records = algorithms.merge_sort(records, key=lambda r: r[1])
    assert sorted_records == [
        ("VPS1003", "Karur"),
        ("VPS1005", "Kumbakonam"),
        ("VPS1001", "Madurai"),
        ("VPS1011", "Madurai"),
        ("VPS1002", "Thanjavur"),
    ]
    assert records == snapshot


def test_find_duplicates_normal_and_edge_cases():
    ids = ["VPS1002", "VPS1005", "VPS1002", "VPS1009", "VPS1005", "VPS1002", "VPS1001"]
    assert algorithms.find_duplicates(ids) == ["VPS1002", "VPS1005"]
    assert algorithms.find_duplicates([]) == []
    assert algorithms.find_duplicates(["VPS1001", "VPS1002", "VPS1003"]) == []


# AI-assisted (Google Antigravity), checked by me
def test_top_k_heaviest_tie_breaking_and_edge_cases():
    parcels = [
        ("VPS1001", 2.5),
        ("VPS1002", 0.8),
        ("VPS1003", 12),
        ("VPS1005", 4.2),
        ("VPS1008", 6.75),
        ("VPS1011", 9.1),
        ("VPS1012", 18.4),
        ("VPS1014", 2),
        ("VPS1016", 5),
        ("VPS1013", 12),
    ]
    assert algorithms.top_k_heaviest(parcels, 3) == ["VPS1012", "VPS1003", "VPS1013"]
    assert algorithms.top_k_heaviest(parcels, 0) == []
    assert algorithms.top_k_heaviest(parcels, -2) == []
    assert algorithms.top_k_heaviest([], 3) == []
    all_ranked = algorithms.top_k_heaviest(parcels, 50)
    assert len(all_ranked) == len(parcels)
    assert all_ranked[0] == "VPS1012"
    assert all_ranked[-1] == "VPS1002"


def test_build_graph_creates_undirected_edges():
    graph = algorithms.build_graph([("Tiruchirappalli", "Thanjavur", 58), ("Thanjavur", "Kumbakonam", 40)])
    assert graph["Tiruchirappalli"]["Thanjavur"] == 58
    assert graph["Thanjavur"]["Tiruchirappalli"] == 58
    assert graph["Thanjavur"]["Kumbakonam"] == 40
    assert graph["Kumbakonam"]["Thanjavur"] == 40


# AI-assisted (Google Antigravity), checked by me
def test_shortest_route_valid_routes():
    graph = _load_roads_graph()
    assert algorithms.shortest_route(graph, "Tiruchirappalli", "Madurai") == (
        165,
        ["Tiruchirappalli", "Dindigul", "Madurai"],
    )
    assert algorithms.shortest_route(graph, "Tiruchirappalli", "Kumbakonam") == (
        98,
        ["Tiruchirappalli", "Thanjavur", "Kumbakonam"],
    )
    assert algorithms.shortest_route(graph, "Karur", "Kumbakonam") == (
        178,
        ["Karur", "Tiruchirappalli", "Thanjavur", "Kumbakonam"],
    )
    assert algorithms.shortest_route(graph, "Madurai", "Ariyalur") == (
        260,
        ["Madurai", "Dindigul", "Tiruchirappalli", "Perambalur", "Ariyalur"],
    )


def test_shortest_route_unreachable_same_town_and_unknown():
    graph = _load_roads_graph()
    assert algorithms.shortest_route(graph, "Tiruchirappalli", "Rameswaram") == (None, [])
    assert algorithms.shortest_route(graph, "Madurai", "Madurai") == (0, ["Madurai"])
    with pytest.raises(ValueError, match="Unknown town: Trichy"):
        algorithms.shortest_route(graph, "Trichy", "Madurai")
    with pytest.raises(ValueError, match="Unknown town: Trichy"):
        algorithms.shortest_route(graph, "Madurai", "Trichy")
