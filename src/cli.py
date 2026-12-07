"""Menu-driven CLI for the Dynamic Vehicle Routing System (Bhubaneswar)."""

from __future__ import annotations

from typing import Callable, Optional

from src.bhubaneswar_data import build_bhubaneswar_network
from src.graph import Metric, RoadGraph, RouteResult


def format_route(graph: RoadGraph, result: RouteResult) -> str:
    """Format a RouteResult into a readable report."""
    src_name = graph.stations[result.source].name
    dst_name = graph.stations[result.destination].name
    if not result.found:
        return (
            f"\n[!] No available route from {src_name} ({result.source}) "
            f"to {dst_name} ({result.destination}) under current road closures.\n"
        )

    lines = [
        f"\nOptimal Route ({result.metric.upper()} priority): "
        f"{src_name} [{result.source}] -> {dst_name} [{result.destination}]",
        f"Total Distance : {result.total_distance_km:.2f} km",
        f"Estimated Time : {result.total_time_min:.2f} min",
        "Path           : " + " -> ".join(
            f"{graph.stations[code].name} ({code})" for code in result.path
        ),
    ]

    if result.segments:
        lines.append("\nTurn-by-turn Segments:")
        for i, seg in enumerate(result.segments, start=1):
            u = str(seg["from"])
            v = str(seg["to"])
            tf = float(seg["traffic_factor"])
            traffic_note = f" [traffic x{tf:.1f}]" if tf != 1.0 else ""
            lines.append(
                f"  {i}. {u} -> {v}: {seg['distance_km']:.2f} km, "
                f"{seg['time_min']:.2f} min{traffic_note}"
            )
    return "\n".join(lines) + "\n"


def print_stations(graph: RoadGraph) -> None:
    """Print a table of all stations in Bhubaneswar."""
    print("\n--- Bhubaneswar Stations ---")
    print(f"{'Code':<6} {'Zone':<15} {'Station Name':<38} {'Notes'}")
    print("-" * 82)
    for st in graph.list_stations():
        print(f"{st.code:<6} {st.zone:<15} {st.name:<38} {st.description}")
    print()


def print_connections(graph: RoadGraph, code: str) -> None:
    """Print direct road connections from a given station."""
    if code not in graph.stations:
        print(f"\n[!] Unknown station code: {code}\n")
        return

    st = graph.stations[code]
    print(f"\n--- Direct Roads from {st.name} ({st.code}) ---")
    for edge in sorted(graph.get_neighbors(code), key=lambda e: e.target):
        target_name = graph.stations[edge.target].name
        status = "BLOCKED" if edge.is_blocked else f"traffic x{edge.traffic_factor:.1f}"
        print(
            f"  -> {edge.target:<4} ({target_name:<36}) | "
            f"{edge.distance_km:>5.1f} km | {edge.effective_time_min():>5.1f} min | {status}"
        )
    print()


def print_all_distances(graph: RoadGraph, source: str, metric: Metric) -> None:
    """Print shortest distance/time from source to every reachable station."""
    if source not in graph.stations:
        print(f"\n[!] Unknown station code: {source}\n")
        return

    results = graph.shortest_paths_from(source, metric=metric)
    print(f"\n--- Shortest {metric.capitalize()} Table from {graph.stations[source].name} ({source}) ---")
    print(f"{'Code':<6} {'Station':<38} {'Dist (km)':>10} {'Time (min)':>12} {'Hops':>6}")
    print("-" * 78)
    for code, res in results.items():
        name = graph.stations[code].name
        if not res.found:
            print(f"{code:<6} {name:<38} {'N/A':>10} {'N/A':>12} {'-':>6}")
        else:
            hops = max(0, len(res.path) - 1)
            print(
                f"{code:<6} {name:<38} {res.total_distance_km:>10.2f} "
                f"{res.total_time_min:>12.2f} {hops:>6}"
            )
    print()


def _ask_station(graph: RoadGraph, prompt: str, input_fn: Callable[[str], str]) -> Optional[str]:
    code = input_fn(prompt).strip().upper()
    if code not in graph.stations:
        print(f"[!] Station code '{code}' not found. Choose option 1 to list valid codes.")
        return None
    return code


def run_menu(
    graph: Optional[RoadGraph] = None,
    input_fn: Callable[[str], str] = input,
) -> None:
    """Run the interactive menu-driven Bhubaneswar navigation application."""
    network = graph or build_bhubaneswar_network()

    menu_text = (
        "\n====================================================\n"
        "  Dynamic Vehicle Routing System - Bhubaneswar\n"
        "  (Powered by Dijkstra's Shortest Path Algorithm)\n"
        "====================================================\n"
        "  1. List all Bhubaneswar stations\n"
        "  2. View road connections from a station\n"
        "  3. Find shortest route by Distance (km)\n"
        "  4. Find fastest route by Travel Time (min)\n"
        "  5. Multi-stop route planner\n"
        "  6. Shortest distance/time matrix from a station\n"
        "  7. Simulate traffic congestion on a road\n"
        "  8. Block / Unblock a road segment\n"
        "  9. Reset all traffic & road closures\n"
        "  0. Exit\n"
        "----------------------------------------------------"
    )

    while True:
        print(menu_text)
        try:
            choice = input_fn("Enter your choice (0-9): ").strip()
        except EOFError:
            print("\nExiting navigation system.")
            break

        if choice == "0":
            print("Thank you for using the Bhubaneswar Dynamic Vehicle Routing System!")
            break
        elif choice == "1":
            print_stations(network)
        elif choice == "2":
            code = _ask_station(network, "Enter station code (e.g. MC, KIIT->KT): ", input_fn)
            if code:
                print_connections(network, code)
        elif choice in {"3", "4"}:
            metric: Metric = "distance" if choice == "3" else "time"
            src = _ask_station(network, "Enter source station code: ", input_fn)
            if not src:
                continue
            dst = _ask_station(network, "Enter destination station code: ", input_fn)
            if not dst:
                continue
            result = network.dijkstra(src, dst, metric=metric)
            print(format_route(network, result))
        elif choice == "5":
            raw_stops = input_fn("Enter comma-separated station codes (e.g. MC,JV,KT): ").strip()
            stops = [s.strip().upper() for s in raw_stops.split(",") if s.strip()]
            if len(stops) < 2 or any(s not in network.stations for s in stops):
                print("[!] Please enter at least 2 valid station codes separated by commas.")
                continue
            metric_in = input_fn("Optimize by (d)istance or (t)ime? [t]: ").strip().lower()
            metric_choice: Metric = "distance" if metric_in == "d" else "time"
            res = network.multi_stop_route(stops, metric=metric_choice)
            if res:
                print(format_route(network, res))
        elif choice == "6":
            src = _ask_station(network, "Enter source station code: ", input_fn)
            if not src:
                continue
            metric_in = input_fn("Metric: (d)istance or (t)ime? [d]: ").strip().lower()
            metric_choice = "time" if metric_in == "t" else "distance"
            print_all_distances(network, src, metric_choice)
        elif choice == "7":
            src = _ask_station(network, "Enter road start station code: ", input_fn)
            if not src:
                continue
            dst = _ask_station(network, "Enter road end station code: ", input_fn)
            if not dst:
                continue
            try:
                factor = float(input_fn("Enter traffic multiplier (e.g. 2.5 for heavy traffic): "))
                network.set_traffic_factor(src, dst, factor)
                print(f"[+] Updated traffic on {src} <-> {dst} to x{factor:.1f}.")
            except ValueError as exc:
                print(f"[!] Could not update traffic: {exc}")
        elif choice == "8":
            src = _ask_station(network, "Enter road start station code: ", input_fn)
            if not src:
                continue
            dst = _ask_station(network, "Enter road end station code: ", input_fn)
            if not dst:
                continue
            action = input_fn("Block or unblock? (b/u): ").strip().lower()
            try:
                network.set_road_blocked(src, dst, blocked=(action != "u"))
                state = "UNBLOCKED" if action == "u" else "BLOCKED"
                print(f"[+] Road {src} <-> {dst} is now {state}.")
            except ValueError as exc:
                print(f"[!] Could not update road status: {exc}")
        elif choice == "9":
            network.reset_dynamic_conditions()
            print("[+] All roads restored to normal traffic and open status.")
        else:
            print("[!] Invalid choice. Please enter a number from 0 to 9.")
