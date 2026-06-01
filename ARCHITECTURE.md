System Architecture
## Overview
This application uses a Discrete Event Simulation (DES) model to manage the complex interactions between multiple buses arriving at shared charging infrastructure. Since each station has only one charger, queues naturally form. The scheduler resolves these queues using a priority-based scoring algorithm.
## Route Constraints & Charging Plans
The total route is 540km (Bengaluru -> A(100) -> B(220) -> C(320) -> D(440) -> Kochi(540)).
A bus has a 240km range. Because of these distances, a bus must charge at least twice.
The two valid minimal charging patterns are:
1. **Plan AC**: Charge at Station A and Station C.
2. **Plan BD**: Charge at Station B and Station D.
The engine dynamically assigns one of these plans to a bus upon departure based on the current load at these stations.
## The Simulation Engine
The `SimulationEngine` uses a priority queue (min-heap) to process events in chronological order.
Supported events:
- `DEPART`: Bus leaves Bengaluru.
- `ARRIVE_STATION`: Bus arrives at a station and joins the queue.
- `CHARGE_END`: Bus finishes charging. The engine then frees the charger and evaluates the queue.
- `ARRIVE_DESTINATION`: Bus reaches Kochi.
## Priority Scoring Algorithm
When a charger becomes available, the `check_station_queue` function evaluates all buses in the queue to decide who charges next. Each bus receives a score calculated as:
`Total Score = (W_wait * S_wait) + (W_fair * S_fair) + (W_eff * S_eff)`
- **Wait Time Score (`S_wait`)**: Normalized score based on the bus's total accumulated wait time. Favors buses that have waited longer.
- **Fairness Score (`S_fair`)**: Normalized score based on how long buses from the same operator have waited overall. Favors operators who have suffered the most total delay.
- **Efficiency Score (`S_eff`)**: Baseline score based on First-Come-First-Serve (FCFS). Favors buses that arrived earlier to maintain network throughput.
The weights (`W_wait`, `W_fair`, `W_eff`) are dynamically adjustable via the Streamlit UI, allowing the user to observe how prioritizing fairness changes the queue resolution compared to pure FCFS.
