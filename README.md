# Dynamic Vehicle Routing System (Bhubaneswar)

A Python menu-driven navigation and vehicle routing simulator for **Bhubaneswar**, built using **Graphs** and **Dijkstra's Shortest Path Algorithm**.

## Features
- **Station Listing**: Lists 16 key Bhubaneswar stations and landmarks (Master Canteen, Airport, Jaydev Vihar, KIIT, Infocity, Khandagiri, C. V. Raman Global University, etc.).
- **Shortest Distance & Fastest Time Routing**: Uses Dijkstra's algorithm (`heapq`) to compute optimal paths by distance (km) or travel time (minutes).
- **Dynamic Traffic & Road Closure Simulation**: Apply traffic multipliers or block/unblock roads in real time to observe dynamic rerouting.
- **Multi-Stop Route Planner**: Plan optimal multi-stop journeys across Bhubaneswar.
- **Shortest Path Matrix**: Compute shortest distances and times from any station to all other stations.

## Project Structure
```text
dynamic-vehicle-routing-system/
├── main.py
├── src/
│   ├── __init__.py
│   ├── bhubaneswar_data.py
│   ├── cli.py
│   └── graph.py
├── tests/
│   └── test_routing.py
└── README.md
```

## Quick Start
No third-party dependencies are required (pure Python 3.10+ standard library).

Run the interactive CLI:
```bash
python main.py
```

Run the test suite:
```bash
python -m unittest discover -s tests -v
```
