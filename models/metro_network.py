

import csv
from collections import defaultdict, deque
from typing import Dict, List, Optional, Tuple, Set
from .station import Station
from .line import Line
from .ticket import Ticket
from .user import User


class MetroNetwork:
    
    def __init__(self):
        self.stations: Dict[str, Station] = {}
        self.lines: Dict[str, Line] = {}
        self.users: Dict[str, User] = {}
        self.graph: Dict[str, List[str]] = defaultdict(list)
        self.base_fare = 2.0
        self.per_station_fare = 1.5
    
    def add_station(self, station: Station) -> None:
        self.stations[station.id] = station
        self._update_graph()
    
    def add_line(self, line: Line) -> None:
        self.lines[line.id] = line
        
        for station_id in line.station_ids:
            if station_id in self.stations:
                self.stations[station_id].add_line(line.id)
        
        self._update_graph()
    
    def add_user(self, user: User) -> None:
        self.users[user.user_id] = user
    
    def _update_graph(self) -> None:
        self.graph.clear()
        
        for station in self.stations.values():
            for connected_id in station.connected_station_ids:
                if connected_id in self.stations:
                    self.graph[station.id].append(connected_id)
        
        for line in self.lines.values():
            for i in range(len(line.station_ids) - 1):
                current_station = line.station_ids[i]
                next_station = line.station_ids[i + 1]
                
                if current_station in self.stations and next_station in self.stations:
                    if next_station not in self.graph[current_station]:
                        self.graph[current_station].append(next_station)
                    if current_station not in self.graph[next_station]:
                        self.graph[next_station].append(current_station)
    
    def find_shortest_path(self, origin: str, destination: str) -> Tuple[List[str], int]:
        
        if origin not in self.stations or destination not in self.stations:
            return [], -1
        
        if origin == destination:
            return [origin], 0
        
        queue = deque([(origin, [origin])])
        visited = {origin}
        
        while queue:
            current_station, path = queue.popleft()
            
            for next_station in self.graph[current_station]:
                if next_station == destination:
                    return path + [next_station], len(path)
                
                if next_station not in visited:
                    visited.add(next_station)
                    queue.append((next_station, path + [next_station]))
        
        return [], -1  
    
    def get_transfer_instructions(self, path: List[str]) -> List[str]:
       
        if len(path) < 2:
            return []
        
        instructions = []
        current_line = None
        current_direction = None
        
        for i in range(len(path) - 1):
            current_station = path[i]
            next_station = path[i + 1]
            
            station_lines = self.stations[current_station].get_lines()
            next_station_lines = self.stations[next_station].get_lines()
            common_lines = station_lines.intersection(next_station_lines)
            
            if not common_lines:
                if current_line:
                    transfer_station = current_station
                    instructions.append(f"Transfer at {self.stations[transfer_station].name}")
                
                for line_id in next_station_lines:
                    line = self.lines[line_id]
                    if line.is_station_on_line(current_station) and line.is_station_on_line(next_station):
                        current_line = line_id
                        break
            else:
                if not current_line:
                    current_line = list(common_lines)[0]
        
        return instructions
    
    def calculate_price(self, path: List[str]) -> float:
        
        if not path:
            return self.base_fare
        
        stations_crossed = len(path) - 1
        return self.base_fare + (stations_crossed * self.per_station_fare)
    
    def purchase_ticket(self, user_id: str, origin: str, destination: str) -> Optional[Ticket]:
        
        if user_id not in self.users:
            return None
        
        path, distance = self.find_shortest_path(origin, destination)
        if distance == -1:
            return None
        
        price = self.calculate_price(path)
        instructions = self.get_transfer_instructions(path)
        
        ticket = Ticket(
            origin_station_id=origin,
            destination_station_id=destination,
            path=path,
            price=price,
            transfer_instructions=instructions
        )
        
        self.users[user_id].purchase_ticket(ticket)
        return ticket
    
    def get_station_by_name(self, name: str) -> Optional[Station]:
        for station in self.stations.values():
            if station.name.lower() == name.lower():
                return station
        return None
    
    def get_line_by_name(self, name: str) -> Optional[Line]:
        for line in self.lines.values():
            if line.name.lower() == name.lower():
                return line
        return None
    
    def get_all_stations(self) -> List[Station]:
        return list(self.stations.values())
    
    def get_all_lines(self) -> List[Line]:
        return list(self.lines.values())
    
    def get_transfer_stations(self) -> List[Station]:
        return [station for station in self.stations.values() if station.is_transfer_station()]
    
    def load_from_csv(self, data_dir: str = "data") -> None:
        import os
        
        stations_file = os.path.join(data_dir, "stations.csv")
        if os.path.exists(stations_file):
            with open(stations_file, 'r', newline='', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    connected_ids = row['connected_station_ids'].split(';') if row['connected_station_ids'] else []
                    station = Station(row['id'], row['name'], connected_ids)
                    self.add_station(station)
        
        lines_file = os.path.join(data_dir, "lines.csv")
        if os.path.exists(lines_file):
            with open(lines_file, 'r', newline='', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    station_ids = row['station_ids'].split(';') if row['station_ids'] else []
                    line = Line(row['id'], row['name'], row['color'], station_ids)
                    self.add_line(line)
        
        users_file = os.path.join(data_dir, "users.csv")
        if os.path.exists(users_file):
            with open(users_file, 'r', newline='', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    user = User.from_dict(row)
                    self.add_user(user)
        
        tickets_file = os.path.join(data_dir, "tickets.csv")
        if os.path.exists(tickets_file):
            with open(tickets_file, 'r', newline='', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    ticket = Ticket.from_dict(row)
                    if row['user_id'] in self.users:
                        self.users[row['user_id']].purchase_ticket(ticket)
    
    def save_to_csv(self, data_dir: str = "data") -> None:
        import os
        
        os.makedirs(data_dir, exist_ok=True)
        
        stations_file = os.path.join(data_dir, "stations.csv")
        with open(stations_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['id', 'name', 'connected_station_ids'])
            for station in self.stations.values():
                writer.writerow([station.id, station.name, ';'.join(station.connected_station_ids)])
        
        lines_file = os.path.join(data_dir, "lines.csv")
        with open(lines_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['id', 'name', 'color', 'station_ids'])
            for line in self.lines.values():
                writer.writerow([line.id, line.name, line.color, ';'.join(line.station_ids)])
        
        users_file = os.path.join(data_dir, "users.csv")
        with open(users_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['user_id', 'name', 'ticket_count'])
            for user in self.users.values():
                writer.writerow([user.user_id, user.name, len(user.purchased_tickets)])
        
        tickets_file = os.path.join(data_dir, "tickets.csv")
        with open(tickets_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['ticket_id', 'user_id', 'origin', 'destination', 'price', 'path', 'instructions', 'date'])
            for user in self.users.values():
                for ticket in user.purchased_tickets:
                    ticket_dict = ticket.to_dict()
                    writer.writerow([
                        ticket_dict['ticket_id'],
                        user.user_id,
                        ticket_dict['origin'],
                        ticket_dict['destination'],
                        ticket_dict['price'],
                        ticket_dict['path'],
                        ticket_dict['instructions'],
                        ticket_dict['date']
                    ])
    
    def get_network_summary(self) -> str:
        transfer_stations = self.get_transfer_stations()
        
        summary = "Metro Network Summary:\n"
        summary += f"Stations: {len(self.stations)}\n"
        summary += f"Lines: {len(self.lines)}\n"
        summary += f"Users: {len(self.users)}\n"
        summary += f"Transfer stations: {len(transfer_stations)}\n"
        
        if transfer_stations:
            summary += "\nTransfer stations:\n"
            for station in transfer_stations:
                summary += f"  - {station.name} (Lines: {', '.join(sorted(station.lines))})\n"
        
        return summary
    
    def __str__(self) -> str:
        return f"MetroNetwork({len(self.stations)} stations, {len(self.lines)} lines, {len(self.users)} users)"
