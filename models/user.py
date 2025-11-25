
from typing import List, Optional
from .ticket import Ticket


class User:
    
    def __init__(self, user_id: str, name: str):
       
        self.user_id = user_id
        self.name = name
        self.purchased_tickets: List[Ticket] = []
    
    def purchase_ticket(self, ticket: Ticket) -> bool:
        
        if ticket not in self.purchased_tickets:
            self.purchased_tickets.append(ticket)
            return True
        return False
    
    def get_ticket_by_id(self, ticket_id: str) -> Optional[Ticket]:
       
        for ticket in self.purchased_tickets:
            if ticket.ticket_id == ticket_id:
                return ticket
        return None
    
    def remove_ticket(self, ticket_id: str) -> bool:
      
        for i, ticket in enumerate(self.purchased_tickets):
            if ticket.ticket_id == ticket_id:
                self.purchased_tickets.pop(i)
                return True
        return False
    
    def view_tickets(self) -> List[Ticket]:
        return self.purchased_tickets.copy()
    
    def get_ticket_count(self) -> int:
        return len(self.purchased_tickets)
    
    def get_total_spent(self) -> float:
        return sum(ticket.price for ticket in self.purchased_tickets)
    
    def get_tickets_by_origin(self, station_id: str) -> List[Ticket]:
        
        return [ticket for ticket in self.purchased_tickets if ticket.origin == station_id]
    
    def get_tickets_by_destination(self, station_id: str) -> List[Ticket]:
        
        return [ticket for ticket in self.purchased_tickets if ticket.destination == station_id]
    
    def get_recent_tickets(self, count: int = 5) -> List[Ticket]:
        
        sorted_tickets = sorted(self.purchased_tickets, 
                              key=lambda t: t.purchase_date, reverse=True)
        return sorted_tickets[:count]
    
    def get_tickets_summary(self) -> str:
        if not self.purchased_tickets:
            return f"{self.name} has no purchased tickets."
        
        total_spent = self.get_total_spent()
        direct_journeys = sum(1 for ticket in self.purchased_tickets if ticket.is_direct_journey())
        transfer_journeys = len(self.purchased_tickets) - direct_journeys
        
        summary = f"Ticket Summary for {self.name}:\n"
        summary += f"Total tickets: {len(self.purchased_tickets)}\n"
        summary += f"Total spent: ${total_spent:.2f}\n"
        summary += f"Direct journeys: {direct_journeys}\n"
        summary += f"Journeys with transfers: {transfer_journeys}\n"
        
        return summary
    
    def to_dict(self) -> dict:
        return {
            'user_id': self.user_id,
            'name': self.name,
            'ticket_count': len(self.purchased_tickets)
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'User':
        return cls(
            user_id=data['user_id'],
            name=data['name']
        )
    
    def __str__(self) -> str:
        return f"User {self.user_id}: {self.name} ({len(self.purchased_tickets)} tickets)"
    
    def __repr__(self) -> str:
        return f"User(id='{self.user_id}', name='{self.name}', tickets={len(self.purchased_tickets)})"
