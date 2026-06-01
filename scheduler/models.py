from dataclasses import dataclass, field
from typing import List, Optional
@dataclass
class Station:
    name: str
    distance: int  # Distance from Bengaluru in km
    charger_occupied: bool = False
    current_bus_id: Optional[str] = None
    queue: List[str] = field(default_factory=list)  # List of bus IDs waiting
@dataclass
class Bus:
    id: str
    operator: str
    start_time: int  # Departure time in minutes from a base time (e.g., 0 = 00:00)
    current_location_km: int = 0
    battery_level: int = 240  # Range in km
    state: str = "WAITING_TO_DEPART"  # WAITING_TO_DEPART, TRAVELING, WAITING_FOR_CHARGER, CHARGING, FINISHED
    
    # Tracking metrics
    total_wait_time: int = 0
    total_travel_time: int = 0
    total_charging_time: int = 0
    arrival_time: int = 0
    
    # Timeline events for plotting
    events: List[dict] = field(default_factory=list)
    
    # Which stations to charge at (e.g., ["A", "C"] or ["B", "D"])
    charge_plan: List[str] = field(default_factory=list)
    
    def log_event(self, time: int, event_type: str, station: str = None, details: str = None):
        self.events.append({
            "time": time,
            "type": event_type,
            "station": station,
            "details": details
        })
@dataclass
class SimEvent:
    time: int
    event_type: str  # DEPART, ARRIVE_STATION, CHARGE_END, ARRIVE_DESTINATION
    bus_id: str
    station_name: Optional[str] = None
    
    def __lt__(self, other):
        # Tie breaker: if times are equal, order by event type or bus_id to be deterministic
        if self.time == other.time:
            return self.event_type < other.event_type
        return self.time < other.time
