
import os
import sys
from typing import Optional

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models.metro_network import MetroNetwork
from models.user import User
from models.ticket import Ticket
from visualization import MetroMapVisualizer


class MetroTicketApp:
    
    def __init__(self):
        self.network = MetroNetwork()
        self.current_user: Optional[User] = None
        self.data_dir = "data"
        
        self.load_data()
    
    def load_data(self) -> None:
        try:
            self.network.load_from_csv(self.data_dir)
            print(" Metro network data loaded successfully!")
        except Exception as e:
            print(f" Warning: Could not load data: {e}")
            print("Starting with empty network...")
    
    def save_data(self) -> None:
        try:
            self.network.save_to_csv(self.data_dir)
            print(" Data saved successfully!")
        except Exception as e:
            print(f" Error saving data: {e}")
    
    def display_welcome(self) -> None:
        print("\n" + "="*60)
        print(" METRO TICKET PURCHASING SYSTEM ")
        print("="*60)
        print("Welcome to the Metro Ticket System!")
        print("Purchase tickets, view routes, and explore the metro network.")
        print("="*60)
    
    def display_main_menu(self) -> None:
        print("\n MAIN MENU")
        print("-" * 30)
        print("1.  User Management")
        print("2.  View Metro Stations")
        print("3.  Purchase Ticket")
        print("4.  View My Tickets")
        print("5.   View Metro Map")
        print("6.  Find Route")
        print("7.  Save Data")
        print("8.  Exit")
        print("-" * 30)
    
    def user_management_menu(self) -> None:
        while True:
            print("\n USER MANAGEMENT")
            print("-" * 25)
            print("1. Login as existing user")
            print("2. Create new user")
            print("3. View all users")
            print("4. Back to main menu")
            
            choice = input("\nEnter your choice (1-4): ").strip()
            
            if choice == "1":
                self.login_user()
            elif choice == "2":
                self.create_user()
            elif choice == "3":
                self.view_all_users()
            elif choice == "4":
                break
            else:
                print(" Invalid choice. Please try again.")
    
    def login_user(self) -> None:
        user_id = input("Enter your User ID: ").strip()
        
        if user_id in self.network.users:
            self.current_user = self.network.users[user_id]
            print(f" Welcome back, {self.current_user.name}!")
        else:
            print(" User not found. Please check your User ID or create a new account.")
    
    def create_user(self) -> None:
        name = input("Enter your name: ").strip()
        if not name:
            print(" Name cannot be empty.")
            return
        
        user_id = f"U{len(self.network.users) + 1:03d}"
        
        user = User(user_id, name)
        self.network.add_user(user)
        self.current_user = user
        
        print(f" Account created successfully!")
        print(f"Your User ID is: {user_id}")
        print(f"Welcome, {name}!")
    
    def view_all_users(self) -> None:
        if not self.network.users:
            print("No users found.")
            return
        
        print("\n ALL USERS")
        print("-" * 20)
        for user in self.network.users.values():
            print(f"ID: {user.user_id} | Name: {user.name} | Tickets: {user.get_ticket_count()}")
    
    def view_metro_stations(self) -> None:
        if not self.network.stations:
            print("No stations found.")
            return
        
        print("\n METRO STATIONS")
        print("-" * 30)
        
        stations_by_line = {}
        for station in self.network.stations.values():
            for line_id in station.lines:
                if line_id not in stations_by_line:
                    stations_by_line[line_id] = []
                stations_by_line[line_id].append(station)
        
        for line_id, stations in stations_by_line.items():
            line = self.network.lines.get(line_id)
            line_name = line.name if line else f"Line {line_id}"
            print(f"\n{line_name}:")
            for station in stations:
                transfer_indicator = " " if station.is_transfer_station() else ""
                print(f"  • {station.name} (ID: {station.id}){transfer_indicator}")
    
    def purchase_ticket(self) -> None:
        if not self.current_user:
            print(" Please login first.")
            return
        
        print("\n PURCHASE TICKET")
        print("-" * 25)
        
        print("Available stations:")
        for station in self.network.stations.values():
            print(f"  • {station.name} (ID: {station.id})")
        
        origin_id = input("\nEnter origin station ID: ").strip()
        if origin_id not in self.network.stations:
            print(" Invalid origin station ID.")
            return
        
        dest_id = input("Enter destination station ID: ").strip()
        if dest_id not in self.network.stations:
            print(" Invalid destination station ID.")
            return
        
        if origin_id == dest_id:
            print(" Origin and destination cannot be the same.")
            return
        
        path, distance = self.network.find_shortest_path(origin_id, dest_id)
        
        if distance == -1:
            print(" No route found between the selected stations.")
            return
        
        price = self.network.calculate_price(path)
        instructions = self.network.get_transfer_instructions(path)
        
        print(f"\n ROUTE INFORMATION")
        print("-" * 25)
        print(f"From: {self.network.stations[origin_id].name}")
        print(f"To: {self.network.stations[dest_id].name}")
        print(f"Distance: {distance} stations")
        print(f"Price: ${price:.2f}")
        
        if instructions:
            print(f"\n TRANSFER INSTRUCTIONS:")
            for i, instruction in enumerate(instructions, 1):
                print(f"  {i}. {instruction}")
        else:
            print("\n Direct journey - no transfers required")
        
        confirm = input(f"\nPurchase ticket for ${price:.2f}? (y/n): ").strip().lower()
        
        if confirm == 'y':
            ticket = self.network.purchase_ticket(self.current_user.user_id, origin_id, dest_id)
            if ticket:
                print(f"\n Ticket purchased successfully!")
                print(f"Ticket ID: {ticket.ticket_id}")
                print(f"Price: ${ticket.price:.2f}")
            else:
                print(" Failed to purchase ticket.")
        else:
            print(" Purchase cancelled.")
    
    def view_my_tickets(self) -> None:
        if not self.current_user:
            print(" Please login first.")
            return
        
        tickets = self.current_user.view_tickets()
        
        if not tickets:
            print(" You have no purchased tickets.")
            return
        
        print(f"\n YOUR TICKETS ({len(tickets)})")
        print("-" * 30)
        
        for i, ticket in enumerate(tickets, 1):
            print(f"\n{i}. Ticket ID: {ticket.ticket_id}")
            print(f"   From: {self.network.stations[ticket.origin].name}")
            print(f"   To: {self.network.stations[ticket.destination].name}")
            print(f"   Price: ${ticket.price:.2f}")
            print(f"   Date: {ticket.purchase_date.strftime('%Y-%m-%d %H:%M')}")
            
            if ticket.transfer_instructions:
                print(f"   Transfers: {len(ticket.transfer_instructions)}")
        
        total_spent = self.current_user.get_total_spent()
        print(f"\n Total spent: ${total_spent:.2f}")
    
    def view_metro_map(self) -> None:
        if not self.network.stations:
            print(" No stations available to display.")
            return
        
        print("\n  METRO MAP")
        print("-" * 20)
        print("Generating metro map...")
        
        try:
            visualizer = MetroMapVisualizer(self.network)
            visualizer.show_map()
        except Exception as e:
            print(f" Error displaying map: {e}")
            print("Make sure matplotlib is installed: pip install matplotlib")
    
    def find_route(self) -> None:
        print("\n FIND ROUTE")
        print("-" * 20)
        
        print("Available stations:")
        for station in self.network.stations.values():
            print(f"  • {station.name} (ID: {station.id})")
        
        origin_id = input("\nEnter origin station ID: ").strip()
        if origin_id not in self.network.stations:
            print(" Invalid origin station ID.")
            return
        
        dest_id = input("Enter destination station ID: ").strip()
        if dest_id not in self.network.stations:
            print("Invalid destination station ID.")
            return
        
        if origin_id == dest_id:
            print(" Origin and destination cannot be the same.")
            return
        
        path, distance = self.network.find_shortest_path(origin_id, dest_id)
        
        if distance == -1:
            print(" No route found between the selected stations.")
            return
        
        print(f"\n ROUTE FOUND")
        print("-" * 20)
        print(f"From: {self.network.stations[origin_id].name}")
        print(f"To: {self.network.stations[dest_id].name}")
        print(f"Distance: {distance} stations")
        print(f"Price: ${self.network.calculate_price(path):.2f}")
        
        print(f"\n  ROUTE PATH:")
        for i, station_id in enumerate(path):
            station = self.network.stations[station_id]
            if i == 0:
                print(f"  {i+1}. {station.name} (START)")
            elif i == len(path) - 1:
                print(f"  {i+1}. {station.name} (END)")
            else:
                print(f"  {i+1}. {station.name}")
        
        instructions = self.network.get_transfer_instructions(path)
        if instructions:
            print(f"\n TRANSFER INSTRUCTIONS:")
            for i, instruction in enumerate(instructions, 1):
                print(f"  {i}. {instruction}")
        else:
            print("\n Direct journey - no transfers required")
        
        show_map = input("\nShow route on map? (y/n): ").strip().lower()
        if show_map == 'y':
            try:
                visualizer = MetroMapVisualizer(self.network)
                visualizer.show_route(path, origin_id, dest_id)
            except Exception as e:
                print(f" Error displaying route map: {e}")
    
    def run(self) -> None:
        self.display_welcome()
        
        while True:
            self.display_main_menu()
            choice = input("\nEnter your choice (1-8): ").strip()
            
            if choice == "1":
                self.user_management_menu()
            elif choice == "2":
                self.view_metro_stations()
            elif choice == "3":
                self.purchase_ticket()
            elif choice == "4":
                self.view_my_tickets()
            elif choice == "5":
                self.view_metro_map()
            elif choice == "6":
                self.find_route()
            elif choice == "7":
                self.save_data()
            elif choice == "8":
                print("\n Thank you for using the Metro Ticket System!")
                print("Goodbye!")
                break
            else:
                print(" Invalid choice. Please try again.")
            
            input("\nPress Enter to continue...")


def main():
    try:
        app = MetroTicketApp()
        app.run()
    except KeyboardInterrupt:
        print("\n\n Application interrupted. Goodbye!")
    except Exception as e:
        print(f"\n An error occurred: {e}")
        print("Please check your installation and try again.")


if __name__ == "__main__":
    main()
