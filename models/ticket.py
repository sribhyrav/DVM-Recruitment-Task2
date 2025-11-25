
import uuid
from datetime import datetime
from typing import List, Optional


class Ticket:
    
    def __init__(self, origin_station_id: str, destination_station_id: str, 
                 path: List[str] = None, price: float = 0.0, 
                 transfer_instructions: List[str] = None, ticket_id: str = None):
       
        self.ticket_id = ticket_id or self.generate_id()
        self.origin = origin_station_id
        self.destination = destination_station_id
        self.path = path or []
        self.price = price
        self.transfer_instructions = transfer_instructions or []
        self.purchase_date = datetime.now()
    
    @staticmethod
    def generate_id() -> str:
        return f"TKT-{str(uuid.uuid4())[:8].upper()}"
    
    def calculate_price(self, base_fare: float = 2.0, per_station_fare: float = 1.5) -> float:
    
        if not self.path:
            return base_fare
        
        stations_crossed = len(self.path) - 1
        self.price = base_fare + (stations_crossed * per_station_fare)
        return self.price
    
    def get_journey_distance(self) -> int:
        return len(self.path) - 1 if self.path else 0
    
    def get_transfer_count(self) -> int:
        return len(self.transfer_instructions)
    
    def is_direct_journey(self) -> bool:
        return len(self.transfer_instructions) == 0
    
    def add_transfer_instruction(self, instruction: str) -> None:
        if instruction not in self.transfer_instructions:
            self.transfer_instructions.append(instruction)
    
    def get_formatted_instructions(self) -> str:
        if not self.transfer_instructions:
            return "Direct journey - no transfers required"
        
        return "\n".join(f"{i+1}. {instruction}" for i, instruction in enumerate(self.transfer_instructions))
    
    def get_journey_summary(self) -> str:
        distance = self.get_journey_distance()
        transfers = self.get_transfer_count()
        
        summary = f"Journey: {self.origin} → {self.destination}\n"
        summary += f"Distance: {distance} stations\n"
        summary += f"Transfers: {transfers}\n"
        summary += f"Price: ${self.price:.2f}\n"
        
        if self.transfer_instructions:
            summary += f"Instructions:\n{self.get_formatted_instructions()}"
        else:
            summary += "Direct journey - no transfers required"
        
        return summary
    
    def to_dict(self) -> dict:
        return {
            'ticket_id': self.ticket_id,
            'origin': self.origin,
            'destination': self.destination,
            'price': self.price,
            'path': ';'.join(self.path) if self.path else '',
            'instructions': '|'.join(self.transfer_instructions) if self.transfer_instructions else '',
            'date': self.purchase_date.strftime('%Y-%m-%d %H:%M:%S')
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Ticket':
        ticket = cls(
            origin_station_id=data['origin'],
            destination_station_id=data['destination'],
            ticket_id=data['ticket_id'],
            price=float(data['price'])
        )
        
        if data.get('path'):
            ticket.path = data['path'].split(';')
        
        if data.get('instructions'):
            ticket.transfer_instructions = data['instructions'].split('|')
        
        if data.get('date'):
            ticket.purchase_date = datetime.strptime(data['date'], '%Y-%m-%d %H:%M:%S')
        
        return ticket
    
    def __str__(self) -> str:
        return f"Ticket {self.ticket_id}: {self.origin} → {self.destination} (${self.price:.2f})"
    
    def __repr__(self) -> str:
        return f"Ticket(id='{self.ticket_id}', origin='{self.origin}', destination='{self.destination}', price={self.price})"
