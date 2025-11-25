
from typing import List, Set


class Station:
    
    def __init__(self, station_id: str, name: str, connected_station_ids: List[str] = None):
        
        self.id = station_id
        self.name = name
        self.connected_station_ids = connected_station_ids or []
        self.lines = set()  
    
    def add_line(self, line_id: str) -> None:
        self.lines.add(line_id)
    
    def remove_line(self, line_id: str) -> None:
        self.lines.discard(line_id)
    
    def get_connected_stations(self) -> List[str]:
        return self.connected_station_ids.copy()
    
    def add_connection(self, station_id: str) -> None:
        if station_id not in self.connected_station_ids:
            self.connected_station_ids.append(station_id)
    
    def remove_connection(self, station_id: str) -> None:
        if station_id in self.connected_station_ids:
            self.connected_station_ids.remove(station_id)
    
    def is_connected_to(self, station_id: str) -> bool:
        return station_id in self.connected_station_ids
    
    def get_lines(self) -> Set[str]:
        return self.lines.copy()
    
    def is_transfer_station(self) -> bool:
        return len(self.lines) > 1
    
    def __str__(self) -> str:
        lines_str = ", ".join(sorted(self.lines)) if self.lines else "No lines"
        return f"Station {self.id}: {self.name} (Lines: {lines_str})"
    
    def __repr__(self) -> str:
        return f"Station(id='{self.id}', name='{self.name}', lines={self.lines}, connected_to={self.connected_station_ids})"
