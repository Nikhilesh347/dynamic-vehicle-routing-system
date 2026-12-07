"""Graph data structures and Dijkstra's shortest-path routing engine."""

from __future__ import annotations

import heapq
from dataclasses import dataclass, field
from typing import Dict, List, Literal, Optional, Tuple

Metric = Literal["distance", "time"]


@dataclass(frozen=True)
class Station:
    """Represents a transit station or landmark in the city network."""

    code: str
    name: str
    zone: str
    description: str = ""


@dataclass
class RoadEdge:
    """Represents a directed road segment between two stations."""

    target: str
    distance_km: float
    base_time_min: float
    traffic_factor: float = 1.0
    is_blocked: bool = False

    def effective_time_min(self) -> float:
        """Return travel time in minutes adjusted for current traffic."""
        return round(self.base_time_min * self.traffic_factor, 2)

    def weight(self, metric: Metric) -> float:
        """Return edge weight for the requested optimization metric."""
        if metric == "distance":
            return self.distance_km
        return self.effective_time_min()


@dataclass
class RouteResult:
    """Result returned by a shortest-path Dijkstra query."""

    source: str
    destination: str
    metric: Metric
    path: List[str]
    total_distance_km: float
    total_time_min: float
    segments: List[Dict[str, object]] = field(default_factory=list)
    found: bool = True


class RoadGraph:
    """Weighted graph supporting dynamic traffic updates and Dijkstra routing."""

    def __init__(self) -> None:
        self.stations: Dict[str, Station] = {}
        self.adjacency: Dict[str, Dict[str, RoadEdge]] = {}

    def add_station(self, station: Station) -> None:
        """Register a station node in the graph."""
        self.stations[station.code] = station
        self.adjacency.setdefault(station.code, {})

    def add_road(
        self,
        source: str,
        target: str,
        distance_km: float,
        base_time_min: float,
        bidirectional: bool = True,
    ) -> None:
        """Add a road edge between two existing stations."""
        if source not in self.stations or target not in self.stations:
            raise ValueError(f"Both stations must exist before adding road: {source} -> {target}")
        if distance_km <= 0 or base_time_min <= 0:
            raise ValueError("Distance and base travel time must be positive.")

        self.adjacency[source][target] = RoadEdge(
            target=target,
            distance_km=distance_km,
            base_time_min=base_time_min,
        )
        if bidirectional:
            self.adjacency[target][source] = RoadEdge(
                target=source,
                distance_km=distance_km,
                base_time_min=base_time_min,
            )

    def set_traffic_factor(
        self,
        source: str,
        target: str,
        factor: float,
        bidirectional: bool = True,
    ) -> None:
        """Update traffic multiplier (>= 0.5) on a road segment."""
        if factor < 0.5:
            raise ValueError("Traffic factor must be at least 0.5.")
        self._get_edge(source, target).traffic_factor = factor
        if bidirectional and source in self.adjacency.get(target, {}):
            self.adjacency[target][source].traffic_factor = factor

    def set_road_blocked(
        self,
        source: str,
        target: str,
        blocked: bool,
        bidirectional: bool = True,
    ) -> None:
        """Block or unblock a road segment to simulate closures/accidents."""
        self._get_edge(source, target).is_blocked = blocked
        if bidirectional and source in self.adjacency.get(target, {}):
            self.adjacency[target][source].is_blocked = blocked

    def reset_dynamic_conditions(self) -> None:
        """Restore all roads to normal traffic (1.0x) and open status."""
        for neighbors in self.adjacency.values():
            for edge in neighbors.values():
                edge.traffic_factor = 1.0
                edge.is_blocked = False

    def _get_edge(self, source: str, target: str) -> RoadEdge:
        if source not in self.adjacency or target not in self.adjacency[source]:
            raise ValueError(f"No direct road from {source} to {target}.")
        return self.adjacency[source][target]

    def list_stations(self) -> List[Station]:
        """Return all stations sorted by station code."""
        return sorted(self.stations.values(), key=lambda s: s.code)

    def get_neighbors(self, code: str) -> List[RoadEdge]:
        """Return outgoing edges from a station."""
        if code not in self.stations:
            raise ValueError(f"Unknown station code: {code}")
        return list(self.adjacency[code].values())

    def dijkstra(self, source: str, destination: str, metric: Metric = "distance") -> RouteResult:
        """Compute the optimal route between two stations using Dijkstra's algorithm."""
        if source not in self.stations:
            raise ValueError(f"Unknown source station: {source}")
        if destination not in self.stations:
            raise ValueError(f"Unknown destination station: {destination}")

        if source == destination:
            return RouteResult(
                source=source,
                destination=destination,
                metric=metric,
                path=[source],
                total_distance_km=0.0,
                total_time_min=0.0,
                segments=[],
                found=True,
            )

        distances: Dict[str, float] = {code: float("inf") for code in self.stations}
        previous: Dict[str, Optional[str]] = {code: None for code in self.stations}
        distances[source] = 0.0

        heap: List[Tuple[float, str]] = [(0.0, source)]

        while heap:
            current_cost, current_node = heapq.heappop(heap)
            if current_cost > distances[current_node]:
                continue
            if current_node == destination:
                break

            for edge in self.adjacency[current_node].values():
                if edge.is_blocked:
                    continue
                new_cost = current_cost + edge.weight(metric)
                if new_cost < distances[edge.target]:
                    distances[edge.target] = new_cost
                    previous[edge.target] = current_node
                    heapq.heappush(heap, (new_cost, edge.target))

        if distances[destination] == float("inf"):
            return RouteResult(
                source=source,
                destination=destination,
                metric=metric,
                path=[],
                total_distance_km=float("inf"),
                total_time_min=float("inf"),
                segments=[],
                found=False,
            )

        path: List[str] = []
        cursor: Optional[str] = destination
        while cursor is not None:
            path.append(cursor)
            cursor = previous[cursor]
        path.reverse()

        total_distance = 0.0
        total_time = 0.0
        segments: List[Dict[str, object]] = []
        for idx in range(len(path) - 1):
            u, v = path[idx], path[idx + 1]
            edge = self.adjacency[u][v]
            seg_time = edge.effective_time_min()
            total_distance += edge.distance_km
            total_time += seg_time
            segments.append(
                {
                    "from": u,
                    "to": v,
                    "distance_km": edge.distance_km,
                    "time_min": seg_time,
                    "traffic_factor": edge.traffic_factor,
                }
            )

        return RouteResult(
            source=source,
            destination=destination,
            metric=metric,
            path=path,
            total_distance_km=round(total_distance, 2),
            total_time_min=round(total_time, 2),
            segments=segments,
            found=True,
        )

    def shortest_paths_from(self, source: str, metric: Metric = "distance") -> Dict[str, RouteResult]:
        """Compute optimal routes from a source station to every station in the network."""
        return {
            code: self.dijkstra(source, code, metric=metric)
            for code in sorted(self.stations.keys())
        }

    def multi_stop_route(self, stops: List[str], metric: Metric = "time") -> Optional[RouteResult]:
        """Find an optimal route visiting an ordered sequence of stops."""
        if len(stops) < 2:
            raise ValueError("At least two stops are required.")

        combined_path: List[str] = []
        combined_segments: List[Dict[str, object]] = []
        total_distance = 0.0
        total_time = 0.0

        for idx in range(len(stops) - 1):
            leg = self.dijkstra(stops[idx], stops[idx + 1], metric=metric)
            if not leg.found:
                return RouteResult(
                    source=stops[0],
                    destination=stops[-1],
                    metric=metric,
                    path=[],
                    total_distance_km=float("inf"),
                    total_time_min=float("inf"),
                    segments=[],
                    found=False,
                )
            if not combined_path:
                combined_path.extend(leg.path)
            else:
                combined_path.extend(leg.path[1:])
            combined_segments.extend(leg.segments)
            total_distance += leg.total_distance_km
            total_time += leg.total_time_min

        return RouteResult(
            source=stops[0],
            destination=stops[-1],
            metric=metric,
            path=combined_path,
            total_distance_km=round(total_distance, 2),
            total_time_min=round(total_time, 2),
            segments=combined_segments,
            found=True,
        )
