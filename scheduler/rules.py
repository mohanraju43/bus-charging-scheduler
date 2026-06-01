from typing import List, Dict
from scheduler.models import Bus
def calculate_priority_scores(
    queue: List[Bus], 
    operator_wait_times: Dict[str, int], 
    weights: Dict[str, float]
) -> List[tuple[float, Bus]]:
    """
    Calculates priority scores for a list of buses in a queue.
    Higher score means higher priority.
    """
    w_wait = weights.get('wait_time', 0.33)
    w_fair = weights.get('fairness', 0.33)
    w_eff = weights.get('efficiency', 0.34)
    
    # Normalize values to a similar scale
    max_wait = max([b.total_wait_time for b in queue]) if queue else 0
    if max_wait == 0: max_wait = 1
    
    max_op_wait = max(operator_wait_times.values()) if operator_wait_times else 0
    if max_op_wait == 0: max_op_wait = 1
    
    scored_queue = []
    for idx, bus in enumerate(queue):
        # 1. Wait time score (higher is better)
        s_wait = bus.total_wait_time / max_wait
        
        # 2. Fairness score (lower operator wait time is better for the operator)
        op_wait = operator_wait_times.get(bus.operator, 0)
        s_fair = (max_op_wait - op_wait) / max_op_wait
        
        # 3. Efficiency score (FCFS baseline: earlier in queue gets higher score)
        s_eff = (len(queue) - idx) / len(queue)
        
        total_score = (w_wait * s_wait) + (w_fair * s_fair) + (w_eff * s_eff)
        scored_queue.append((total_score, bus))
        
    # Sort descending by score
    scored_queue.sort(key=lambda x: x[0], reverse=True)
    return scored_queue
def choose_charge_plan(bus_id: str, stations: dict) -> List[str]:
    """
    Decides between Plan 1 ["A", "C"] and Plan 2 ["B", "D"].
    We balance load by checking the current queue lengths.
    """
    # Assuming stations dict maps name to Station object
    q_ac = len(stations["A"].queue) + (1 if stations["A"].charger_occupied else 0) + \
           len(stations["C"].queue) + (1 if stations["C"].charger_occupied else 0)
    q_bd = len(stations["B"].queue) + (1 if stations["B"].charger_occupied else 0) + \
           len(stations["D"].queue) + (1 if stations["D"].charger_occupied else 0)
    
    if q_ac < q_bd:
        return ["A", "C"]
    elif q_bd < q_ac:
        return ["B", "D"]
    else:
        # Tie breaker based on bus_id hash to distribute evenly
        return ["A", "C"] if hash(bus_id) % 2 == 0 else ["B", "D"]
