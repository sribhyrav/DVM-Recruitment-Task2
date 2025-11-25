
import csv
import os
from django.core.management.base import BaseCommand
from django.conf import settings
from metro.models import MetroLine, Station


class Command(BaseCommand):
    help = 'Load initial metro data from CSV files'

    def handle(self, *args, **options):
        data_dir = os.path.join(settings.BASE_DIR, 'data')
        
        stations_file = os.path.join(data_dir, 'stations.csv')
        if os.path.exists(stations_file):
            self.stdout.write('Loading stations...')
            with open(stations_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    station_id = row['id'].strip()
                    name = row['name'].strip()
                    
                    if not Station.objects.filter(id=station_id).exists():
                        Station.objects.create(id=station_id, name=name)
                        self.stdout.write(self.style.SUCCESS(f'Created station: {name} ({station_id})'))
                    else:
                        self.stdout.write(self.style.WARNING(f'Station already exists: {station_id}'))
        
        lines_file = os.path.join(data_dir, 'lines.csv')
        if os.path.exists(lines_file):
            self.stdout.write('Loading lines...')
            with open(lines_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    line_id = row['id'].strip()
                    name = row['name'].strip()
                    color = row['color'].strip()
                    station_ids = [s.strip() for s in row['station_ids'].split(';') if s.strip()]
                    
                    if not MetroLine.objects.filter(id=line_id).exists():
                        line = MetroLine.objects.create(id=line_id, name=name, color=color)
                        
                        stations = Station.objects.filter(id__in=station_ids)
                        line.stations.set(stations)
                        
                        for station in stations:
                            station.lines.add(line)
                        
                        self.stdout.write(self.style.SUCCESS(f'Created line: {name} ({line_id}) with {stations.count()} stations'))
                    else:
                        self.stdout.write(self.style.WARNING(f'Line already exists: {line_id}'))
        
        self.stdout.write(self.style.SUCCESS('Data loading completed!'))

