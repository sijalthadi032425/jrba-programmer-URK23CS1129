import argparse
import csv
import json
import sys
from pathlib import Path

from algorithms import build_graph, shortest_route
from models import Hub, make_parcel


# AI-assisted (Google Antigravity), checked by me
def load_bookings(path):
    """Load valid parcels into a Hub and return (hub, rejected) with exact file line numbers."""
    hub = Hub("Tiruchirappalli")
    rejected = []

    with open(path, mode="r", newline="", encoding="utf-8") as handle:
        reader = csv.reader(handle)
        for line_no, raw_row in enumerate(reader, start=1):
            if line_no == 1:
                continue

            row = [cell.strip() for cell in raw_row]
            if not row or all(cell == "" for cell in row):
                continue

            if len(row) != 5:
                rejected.append(
                    {"line": line_no, "reason": f"Expected 5 columns, got {len(row)}"}
                )
                continue

            parcel_id, sender, destination, weight_text, service = row
            try:
                weight_kg = float(weight_text)
            except ValueError:
                rejected.append(
                    {"line": line_no, "reason": f"Invalid weight: {weight_text!r}"}
                )
                continue

            try:
                parcel = make_parcel(parcel_id, sender, destination, weight_kg, service)
                hub.add(parcel)
            except ValueError as exc:
                rejected.append({"line": line_no, "reason": str(exc)})

    return hub, rejected


# AI-assisted (Google Antigravity), checked by me
def _load_roads(path):
    """Read road edges from CSV and return an undirected graph."""
    rows = []
    with open(path, mode="r", newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            km_value = float(row["km"].strip())
            km = int(km_value) if km_value.is_integer() else km_value
            rows.append((row["from"].strip(), row["to"].strip(), km))
    return build_graph(rows)


def _cmd_summary(bookings_path):
    """Print the 4-line booking summary report."""
    try:
        hub, rejected = load_bookings(bookings_path)
    except FileNotFoundError:
        print(f"Error: file not found: {bookings_path}", file=sys.stderr)
        return 1

    service_counts = {}
    for parcel in hub:
        service_counts[parcel.service] = service_counts.get(parcel.service, 0) + 1
    by_service = ", ".join(
        f"{service}={service_counts[service]}" for service in sorted(service_counts)
    )

    print(f"Valid bookings: {len(hub)}")
    print(f"Rejected rows: {len(rejected)}")
    print(f"Total charge: Rs {hub.total_revenue()}")
    print(f"By service: {by_service}")
    return 0


# AI-assisted (Google Antigravity), checked by me
def _cmd_export(bookings_path, output_path):
    """Export valid bookings and rejected rows to a JSON file."""
    try:
        hub, rejected = load_bookings(bookings_path)
    except FileNotFoundError:
        print(f"Error: file not found: {bookings_path}", file=sys.stderr)
        return 1

    report = {
        "valid_count": len(hub),
        "rejected": rejected,
        "total_charge": hub.total_revenue(),
        "parcels": [parcel.to_dict() for parcel in hub],
    }

    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with open(destination, mode="w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2)

    print(f"Wrote {output_path} ({len(hub)} parcels)")
    return 0


# AI-assisted (Google Antigravity), checked by me
def _cmd_route(origin, destination, roads_path):
    """Find and print the shortest van route between two towns."""
    try:
        graph = _load_roads(roads_path)
    except FileNotFoundError:
        print(f"Error: file not found: {roads_path}", file=sys.stderr)
        return 1

    try:
        total_km, path = shortest_route(graph, origin, destination)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if total_km is None:
        print(f"No route from {origin} to {destination}")
        return 0

    print(f"{' -> '.join(path)} ({total_km} km)")
    return 0


# AI-assisted (Google Antigravity), checked by me
def build_parser():
    """Create the CLI argument parser for summary, export, and route."""
    parser = argparse.ArgumentParser(
        prog="vps.py",
        description="Vaigai Parcel Service (VPS) command-line tool.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    summary_parser = subparsers.add_parser("summary", help="Show booking summary")
    summary_parser.add_argument("bookings", help="Path to bookings CSV file")

    export_parser = subparsers.add_parser("export", help="Export bookings report to JSON")
    export_parser.add_argument("bookings", help="Path to bookings CSV file")
    export_parser.add_argument("output", help="Path to output JSON file")

    route_parser = subparsers.add_parser("route", help="Find shortest route between two towns")
    route_parser.add_argument("origin", help="Starting town")
    route_parser.add_argument("destination", help="Destination town")
    route_parser.add_argument(
        "--roads",
        default="data/roads.csv",
        help="Path to roads CSV file (default: data/roads.csv)",
    )

    return parser


def main(argv=None):
    """Run the VPS CLI and return an exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "summary":
        return _cmd_summary(args.bookings)
    if args.command == "export":
        return _cmd_export(args.bookings, args.output)
    if args.command == "route":
        return _cmd_route(args.origin, args.destination, args.roads)
    return 1


if __name__ == "__main__":
    sys.exit(main())
