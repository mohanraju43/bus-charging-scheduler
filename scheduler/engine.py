import heapq
from typing import List, Dict, Any
from scheduler.models import Bus, Station, SimEvent
from scheduler.rules import calculate_priority_scores, choose_charge_plan
class SimulationEngine:
    def __init__(self, buses_data: List[Dict[str, Any]], weights: Dict[str, float]):
        self.weights = weights
        self.buses = {}
        for b_data in buses_data:
            start_mins = self.parse_time(b_data["start_time"])
            bus = Bus(id=b_data["id"], operator=b_data["operator"], start_time=start_mins)
            self.buses[bus.id] = bus
            
        self.stations = {
            "A": Station("A", 100),
            "B": Station("B", 220),
            "C": Station("C", 320),
            "D": Station("D", 440)
        }
        self.destination_km = 540
        self.charge_time = 25
        self.speed_km_per_min = 1.0  # Assumes 60 km/h, meaning 1 km per minute
        
        self.event_queue = []
        self.operator_wait_times = {b.operator: 0 for b in self.buses.values()}
        self.current_time = 0
        
    def parse_time(self, time_str: str) -> int:
        if isinstance(time_str, int): return time_str
        h, m = map(int, time_str.split(':'))
        return h * 60 + m
    def run(self) -> Dict[str, Bus]:
        # Initialize departure events
        for bus in self.buses.values():
            heapq.heappush(self.event_queue, SimEvent(bus.start_time, "DEPART", bus.id))
            
        while self.event_queue:
            event = heapq.heappop(self.event_queue)
            self.current_time = event.time
            self.process_event(event)
            
        return self.buses
    def process_event(self, event: SimEvent):
        bus = self.buses[event.bus_id]
        
        if event.event_type == "DEPART":
            bus.charge_plan = choose_charge_plan(bus.id, self.stations)
            bus.state = "TRAVELING"
            bus.log_event(self.current_time, "DEPART", details=f"Plan: {bus.charge_plan}")
            
            next_station_name = bus.charge_plan[0]
            dist = self.stations[next_station_name].distance
            travel_time = int(dist / self.speed_km_per_min)
            heapq.heappush(self.event_queue, SimEvent(self.current_time + travel_time, "ARRIVE_STATION", bus.id, next_station_name))
            
        elif event.event_type == "ARRIVE_STATION":
            station = self.stations[event.station_name]
            travel_dist = station.distance - bus.current_location_km
            bus.battery_level -= travel_dist
            bus.total_travel_time += int(travel_dist / self.speed_km_per_min)
            bus.current_location_km = station.distance
            bus.state = "WAITING_FOR_CHARGER"
            
            bus.log_event(self.current_time, "ARRIVE_STATION", station.name)
            station.queue.append(bus.id)
            self.check_station_queue(station)
            
        elif event.event_type == "CHARGE_END":
            station = self.stations[event.station_name]
            bus.battery_level = 240
            bus.total_charging_time += self.charge_time
            bus.state = "TRAVELING"
            
            bus.log_event(self.current_time, "CHARGE_END", station.name)
            
            station.charger_occupied = False
            station.current_bus_id = None
            self.check_station_queue(station)
            
            curr_plan_idx = bus.charge_plan.index(station.name)
            if curr_plan_idx + 1 < len(bus.charge_plan):
                next_station_name = bus.charge_plan[curr_plan_idx + 1]
                dist = self.stations[next_station_name].distance - bus.current_location_km
                travel_time = int(dist / self.speed_km_per_min)
                heapq.heappush(self.event_queue, SimEvent(self.current_time + travel_time, "ARRIVE_STATION", bus.id, next_station_name))
            else:
                dist = self.destination_km - bus.current_location_km
                travel_time = int(dist / self.speed_km_per_min)
                heapq.heappush(self.event_queue, SimEvent(self.current_time + travel_time, "ARRIVE_DESTINATION", bus.id))
                
        elif event.event_type == "ARRIVE_DESTINATION":
            travel_dist = self.destination_km - bus.current_location_km
            bus.battery_level -= travel_dist
            bus.total_travel_time += int(travel_dist / self.speed_km_per_min)
            bus.current_location_km = self.destination_km
            bus.state = "FINISHED"
            bus.arrival_time = self.current_time
            bus.log_event(self.current_time, "ARRIVE_DESTINATION", details="Arrived at Kochi")
    def check_station_queue(self, station: Station):
        if not station.charger_occupied and station.queue:
            queue_buses = [self.buses[bid] for bid in station.queue]
            
            # Temporarily add the current wait time to total_wait_time for scoring
            for b in queue_buses:
                arrive_event = next(e for e in reversed(b.events) if e["type"] == "ARRIVE_STATION" and e["station"] == station.name)
                current_wait = self.current_time - arrive_event["time"]
                b.total_wait_time += current_wait
                
            scored_queue = calculate_priority_scores(queue_buses, self.operator_wait_times, self.weights)
            
            # Revert the temporary addition
            for b in queue_buses:
                arrive_event = next(e for e in reversed(b.events) if e["type"] == "ARRIVE_STATION" and e["station"] == station.name)
                current_wait = self.current_time - arrive_event["time"]
                b.total_wait_time -= current_wait
                
            next_bus = scored_queue[0][1]
            station.queue.remove(next_bus.id)
            
            arrive_event = next(e for e in reversed(next_bus.events) if e["type"] == "ARRIVE_STATION" and e["station"] == station.name)
            actual_wait_time = self.current_time - arrive_event["time"]
            
            next_bus.total_wait_time += actual_wait_time
            self.operator_wait_times[next_bus.operator] += actual_wait_time
            
            station.charger_occupied = True
            station.current_bus_id = next_bus.id
            next_bus.state = "CHARGING"
            next_bus.log_event(self.current_time, "CHARGE_START", station.name)
            
            heapq.heappush(self.event_queue, SimEvent(self.current_time + self.charge_time, "CHARGE_END", next_bus.id, station.name))
