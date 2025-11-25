
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch
import numpy as np
from typing import Dict, List, Tuple, Optional
from models.station import Station
from models.line import Line
from models.metro_network import MetroNetwork


class MetroMapVisualizer:
    
    def __init__(self, network: MetroNetwork):
        
        self.network = network
        self.fig = None
        self.ax = None
        self.station_positions = {}
        self.line_colors = {}
        
        for line in network.lines.values():
            self.line_colors[line.id] = line.color
    
    def _calculate_station_positions(self) -> Dict[str, Tuple[float, float]]:
        
        positions = {}
        
        line_stations = {}
        for line in self.network.lines.values():
            line_stations[line.id] = line.station_ids
        
        grid_size = int(np.ceil(np.sqrt(len(self.network.stations))))
        station_list = list(self.network.stations.keys())
        
        for i, station_id in enumerate(station_list):
            row = i // grid_size
            col = i % grid_size
            positions[station_id] = (col, -row)  
        
        return positions
    
    def _draw_line_segments(self) -> None:
        """Draw line segments between stations."""
        for line in self.network.lines.values():
            if len(line.station_ids) < 2:
                continue
            
            line_positions = []
            for station_id in line.station_ids:
                if station_id in self.station_positions:
                    line_positions.append(self.station_positions[station_id])
            
            if len(line_positions) < 2:
                continue
            
            x_coords = [pos[0] for pos in line_positions]
            y_coords = [pos[1] for pos in line_positions]
            
            self.ax.plot(x_coords, y_coords, 
                        color=line.color, 
                        linewidth=4, 
                        alpha=0.7,
                        label=line.name)
    
    def _draw_stations(self) -> None:
        for station_id, (x, y) in self.station_positions.items():
            station = self.network.stations[station_id]
            
            # Determine station size based on whether it's a transfer station
            size = 100 if station.is_transfer_station() else 60
            
            # Draw station circle
            self.ax.scatter(x, y, s=size, c='white', edgecolors='black', 
                           linewidth=2, zorder=3)
            
            self.ax.annotate(station.name, (x, y), 
                           xytext=(0, 10), textcoords='offset points',
                           ha='center', va='bottom', fontsize=8,
                           bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.8))
    
    def _draw_legend(self) -> None:
        handles, labels = self.ax.get_legend_handles_labels()
        if handles:
            self.ax.legend(handles, labels, loc='upper left', bbox_to_anchor=(0, 1))
    
    def create_metro_map(self, figsize: Tuple[int, int] = (12, 10), 
                        title: str = "Metro Network Map") -> plt.Figure:
       
        self.fig, self.ax = plt.subplots(figsize=figsize)
        self.station_positions = self._calculate_station_positions()
        
        self.ax.set_aspect('equal')
        self.ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
        
        self._draw_line_segments()
        
        self._draw_stations()
        
        self._draw_legend()
    
        self.ax.set_xticks([])
        self.ax.set_yticks([])
        self.ax.spines['top'].set_visible(False)
        self.ax.spines['right'].set_visible(False)
        self.ax.spines['bottom'].set_visible(False)
        self.ax.spines['left'].set_visible(False)
        
        self.ax.margins(0.1)
        
        plt.tight_layout()
        return self.fig
    
    def show_map(self, save_path: Optional[str] = None) -> None:
        """
        Display or save the metro map.
        
        Args:
            save_path: Path to save the image (optional)
        """
        if self.fig is None:
            self.create_metro_map()
        
        if save_path:
            self.fig.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Metro map saved to: {save_path}")
        else:
            plt.show()
    
    def create_route_map(self, path: List[str], 
                        origin: str, destination: str,
                        figsize: Tuple[int, int] = (12, 10)) -> plt.Figure:
       
        self.fig, self.ax = plt.subplots(figsize=figsize)
        self.station_positions = self._calculate_station_positions()
        
        self.ax.set_aspect('equal')
        self.ax.set_title(f"Route: {self.network.stations[origin].name} → {self.network.stations[destination].name}", 
                         fontsize=16, fontweight='bold', pad=20)
        
        for line in self.network.lines.values():
            if len(line.station_ids) < 2:
                continue
            
            line_positions = []
            for station_id in line.station_ids:
                if station_id in self.station_positions:
                    line_positions.append(self.station_positions[station_id])
            
            if len(line_positions) >= 2:
                x_coords = [pos[0] for pos in line_positions]
                y_coords = [pos[1] for pos in line_positions]
                self.ax.plot(x_coords, y_coords, 
                            color=line.color, 
                            linewidth=2, 
                            alpha=0.3)
        
        if len(path) >= 2:
            route_positions = []
            for station_id in path:
                if station_id in self.station_positions:
                    route_positions.append(self.station_positions[station_id])
            
            if len(route_positions) >= 2:
                x_coords = [pos[0] for pos in route_positions]
                y_coords = [pos[1] for pos in route_positions]
                self.ax.plot(x_coords, y_coords, 
                            color='red', 
                            linewidth=6, 
                            alpha=0.8,
                            label='Your Route')
        
        for station_id, (x, y) in self.station_positions.items():
            station = self.network.stations[station_id]
            
            if station_id == origin:
                color = 'green'
                size = 120
                label = 'Origin'
            elif station_id == destination:
                color = 'red'
                size = 120
                label = 'Destination'
            elif station_id in path:
                color = 'orange'
                size = 80
                label = 'Route Station'
            else:
                color = 'lightgray'
                size = 60
                label = 'Other Station'
            
            self.ax.scatter(x, y, s=size, c=color, edgecolors='black', 
                           linewidth=2, zorder=3, label=label if station_id in [origin, destination] else "")
            
            self.ax.annotate(station.name, (x, y), 
                           xytext=(0, 10), textcoords='offset points',
                           ha='center', va='bottom', fontsize=8,
                           bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.8))
        
        handles, labels = self.ax.get_legend_handles_labels()
        by_label = dict(zip(labels, handles))
        if by_label:
            self.ax.legend(by_label.values(), by_label.keys(), loc='upper left', bbox_to_anchor=(0, 1))
        
        self.ax.set_xticks([])
        self.ax.set_yticks([])
        for spine in self.ax.spines.values():
            spine.set_visible(False)
        
        self.ax.margins(0.1)
        plt.tight_layout()
        return self.fig
    
    def show_route(self, path: List[str], origin: str, destination: str,
                  save_path: Optional[str] = None) -> None:
       
        self.create_route_map(path, origin, destination)
        
        if save_path:
            self.fig.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Route map saved to: {save_path}")
        else:
            plt.show()


def create_metro_map(network: MetroNetwork, save_path: Optional[str] = None) -> None:
    
    visualizer = MetroMapVisualizer(network)
    visualizer.show_map(save_path)


def create_route_map(network: MetroNetwork, path: List[str], 
                    origin: str, destination: str,
                    save_path: Optional[str] = None) -> None:
   
    visualizer = MetroMapVisualizer(network)
    visualizer.show_route(path, origin, destination, save_path)
