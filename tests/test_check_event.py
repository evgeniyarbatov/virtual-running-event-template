import unittest
from typing import Any

import polyline

from scripts.check_event import route_problems

# About 111 km due north.
ROUTE = [(10.0, 106.0), (10.5, 106.0), (11.0, 106.0)]
MAKEFILE = "START_POINT = 10.0,106.0\nFINISH_POINT = 11.0,106.0\n"


class RouteProblemsTests(unittest.TestCase):
    def setUp(self) -> None:
        encoded = polyline.encode(ROUTE)
        self.config: dict[str, Any] = {
            "event_polyline": encoded,
            "event_subtitle": "111 km - 4 weeks",
        }
        self.map: dict[str, Any] = {"polyline": encoded, "current_location": [10.0, 106.0]}
        self.metadata: dict[str, Any] = {
            "total_distance": 110.6,
            "start_time": 1,
            "finish_time": 2,
        }

    def problems(self, makefile: str = MAKEFILE) -> list[str]:
        return route_problems(self.config, self.map, self.metadata, makefile)

    def test_matching_files_have_no_problems(self) -> None:
        self.assertEqual(self.problems(), [])

    def test_old_route_on_the_site_is_reported(self) -> None:
        self.map["polyline"] = polyline.encode([(45.0, 141.0), (31.0, 130.0)])
        self.assertEqual(len(self.problems()), 1)
        self.assertIn("make render", self.problems()[0])

    def test_distances_that_disagree_with_the_route_are_reported(self) -> None:
        self.metadata["total_distance"] = 2705.65
        self.config["event_subtitle"] = "2,705 km - 4 weeks"
        self.assertEqual(len(self.problems()), 2)

    def test_makefile_points_of_another_route_are_reported(self) -> None:
        found = self.problems("START_POINT = 45.5,141.9\nFINISH_POINT = 11.0,106.0\n")
        self.assertEqual(len(found), 1)
        self.assertIn("START_POINT", found[0])


if __name__ == "__main__":
    unittest.main()
