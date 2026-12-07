"""Unit tests for the Dynamic Vehicle Routing System."""

import io
import unittest
from contextlib import redirect_stdout

from src.bhubaneswar_data import build_bhubaneswar_network
from src.cli import run_menu


class TestDynamicVehicleRouting(unittest.TestCase):
    def setUp(self) -> None:
        self.graph = build_bhubaneswar_network()

    def test_station_count_and_known_landmarks(self) -> None:
        stations = self.graph.list_stations()
        self.assertGreaterEqual(len(stations), 15)
        self.assertIn("MC", self.graph.stations)
        self.assertIn("CV", self.graph.stations)
        self.assertIn("KT", self.graph.stations)

    def test_dijkstra_shortest_distance(self) -> None:
        result = self.graph.dijkstra("MC", "KT", metric="distance")
        self.assertTrue(result.found)
        self.assertEqual(result.path, ["MC", "AV", "JV", "PT", "KT"])
        self.assertAlmostEqual(result.total_distance_km, 14.6, places=1)

    def test_dynamic_traffic_rerouting(self) -> None:
        # Baseline fastest route from AV to PT goes via VV -> PT (1.9 + 7.4 = 9.3 km, 5 + 16 = 21 min)
        baseline = self.graph.dijkstra("AV", "PT", metric="time")
        self.assertEqual(baseline.path, ["AV", "VV", "PT"])

        # Simulate severe congestion on VV <-> PT (4x delay)
        self.graph.set_traffic_factor("VV", "PT", 4.0)
        rerouted = self.graph.dijkstra("AV", "PT", metric="time")
        self.assertTrue(rerouted.found)
        self.assertNotEqual(rerouted.path, ["AV", "VV", "PT"])
        self.assertLess(rerouted.total_time_min, 69.0)

    def test_road_blockage_and_reset(self) -> None:
        # Block all roads out of NK to simulate isolation
        self.graph.set_road_blocked("KT", "NK", True)
        self.graph.set_road_blocked("IC", "NK", True)
        blocked_res = self.graph.dijkstra("MC", "NK", metric="distance")
        self.assertFalse(blocked_res.found)

        # Reset restores reachability
        self.graph.reset_dynamic_conditions()
        restored_res = self.graph.dijkstra("MC", "NK", metric="distance")
        self.assertTrue(restored_res.found)

    def test_multi_stop_route(self) -> None:
        route = self.graph.multi_stop_route(["MC", "JV", "KT"], metric="time")
        self.assertIsNotNone(route)
        assert route is not None
        self.assertTrue(route.found)
        self.assertIn("JV", route.path)
        self.assertEqual(route.path[0], "MC")
        self.assertEqual(route.path[-1], "KT")

    def test_cli_menu_flow(self) -> None:
        inputs = iter(["1", "3", "MC", "AP", "0"])
        buf = io.StringIO()
        with redirect_stdout(buf):
            run_menu(self.graph, input_fn=lambda _: next(inputs))
        output = buf.getvalue()
        self.assertIn("Master Canteen", output)
        self.assertIn("Total Distance : 4.20 km", output)


if __name__ == "__main__":
    unittest.main()
