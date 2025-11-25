

from typing import List, Optional


class Line:
    
    def __init__(self, line_id: str, name: str, color: str, station_ids: List[str] = None):
       
        self.id = line_id
        self.name = name
        self.color = color
        self.station_ids = station_ids or []
    
    def add_station(self, station_id: str, position: Optional[int] = None) -> None:
        
        if position is None:
            self.station_ids.append(station_id)
        else:
            self.station_ids.insert(position, station_id)
    
    def remove_station(self, station_id: str) -> bool:
        
        if station_id in self.station_ids:
            self.station_ids.remove(station_id)
            return True
        return False
    
    def get_station_index(self, station_id: str) -> Optional[int]:
       
        try:
            return self.station_ids.index(station_id)
        except ValueError:
            return None
    
    def is_station_on_line(self, station_id: str) -> bool:
        
        return station_id in self.station_ids
    
    def get_stations(self) -> List[str]:
        return self.station_ids.copy()
    
    def get_station_count(self) -> int:
        return len(self.station_ids)
    
    def get_adjacent_stations(self, station_id: str) -> List[str]:
     
        if not self.is_station_on_line(station_id):
            return []
        
        index = self.get_station_index(station_id)
        adjacent = []
        
        if index > 0:
            adjacent.append(self.station_ids[index - 1])
        if index < len(self.station_ids) - 1:
            adjacent.append(self.station_ids[index + 1])
        
        return adjacent
    
    def get_stations_between(self, start_station: str, end_station: str) -> List[str]:
       
        if not (self.is_station_on_line(start_station) and self.is_station_on_line(end_station)):
            return []
        
        start_index = self.get_station_index(start_station)
        end_index = self.get_station_index(end_station)
        
        if start_index is None or end_index is None:
            return []
        
        if start_index > end_index:
            start_index, end_index = end_index, start_index
        
        return self.station_ids[start_index + 1:end_index]
    
    def __str__(self) -> str:
        return f"Line {self.id}: {self.name} ({self.color}) - {len(self.station_ids)} stations"
    
    def __repr__(self) -> str:
        return f"Line(id='{self.id}', name='{self.name}', color='{self.color}', stations={self.station_ids})"
