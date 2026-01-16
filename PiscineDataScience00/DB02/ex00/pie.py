#!/usr/bin/env python3

"""
Exercise 00: American Apple Pie
Create a pie chart showing what people do on the site
Data source: Data Warehouse (fusion table from DB01)
"""

import subprocess
import math

# Database configuration
DB_USER = 'cadenegr'
DB_NAME = 'piscineds'
DB_PASSWORD = 'mysecretpassword'
DB_HOST = 'localhost'

def get_event_type_distribution():
    """Query fusion table to get event_type distribution."""
    try:
        env_vars = {'PGPASSWORD': DB_PASSWORD}
        
        query = """
        SELECT event_type, COUNT(*) as count 
        FROM fusion 
        GROUP BY event_type 
        ORDER BY count DESC;
        """
        
        result = subprocess.run(
            ['psql', '-U', DB_USER, '-d', DB_NAME, '-h', DB_HOST, '-c', query],
            env={**subprocess.os.environ, **env_vars},
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            # Parse output to extract event types and counts
            lines = result.stdout.strip().split('\n')
            event_types = []
            counts = []
            
            skip_header = True
            for line in lines:
                line = line.strip()
                # Skip formatting lines
                if line.startswith('-') or line.startswith('(') or not line:
                    continue
                # Skip column header
                if skip_header and 'event_type' in line:
                    skip_header = False
                    continue
                
                if line:
                    # Parse "event_type | count" format
                    parts = line.split('|')
                    if len(parts) == 2:
                        event_type = parts[0].strip()
                        count = int(parts[1].strip())
                        event_types.append(event_type)
                        counts.append(count)
            
            return event_types, counts
        else:
            print(f"✗ Error querying database: {result.stderr}")
            return None, None
    except Exception as e:
        print(f"✗ Error: {e}")
        return None, None

def create_pie_chart(event_types, counts):
    """Create pie chart as SVG file."""
    try:
        # Create SVG pie chart
        total = sum(counts)
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8']
        
        # SVG dimensions
        size = 400
        center_x = size / 2
        center_y = size / 2
        radius = 150
        
        # Build SVG
        svg_lines = [
            f'<svg width="{size}" height="{size + 80}" xmlns="http://www.w3.org/2000/svg">',
            '<style>',
            '  .pie-label { font-size: 14px; font-weight: bold; text-anchor: middle; }',
            '  .title { font-size: 18px; font-weight: bold; text-anchor: middle; }',
            '</style>',
            f'<text x="{center_x}" y="25" class="title">User Activity Distribution</text>',
            f'<text x="{center_x}" y="45" class="pie-label" style="font-size: 12px">(What people do on the site)</text>'
        ]
        
        # Calculate pie slices
        start_angle = -90  # Start from top
        for i, (event_type, count) in enumerate(zip(event_types, counts)):
            percentage = (count / total) * 100
            angle = (count / total) * 360
            
            # Calculate slice endpoints
            start_rad = math.radians(start_angle)
            end_rad = math.radians(start_angle + angle)
            
            x1 = center_x + radius * math.cos(start_rad)
            y1 = center_y + radius * math.sin(start_rad)
            x2 = center_x + radius * math.cos(end_rad)
            y2 = center_y + radius * math.sin(end_rad)
            
            # Large arc flag
            large_arc = 1 if angle > 180 else 0
            
            # Draw slice
            path = f'M {center_x} {center_y} L {x1} {y1} A {radius} {radius} 0 {large_arc} 1 {x2} {y2} Z'
            svg_lines.append(f'<path d="{path}" fill="{colors[i % len(colors)]}" stroke="white" stroke-width="2"/>')
            
            # Add label
            mid_angle = start_angle + angle / 2
            label_rad = math.radians(mid_angle)
            label_x = center_x + (radius * 0.65) * math.cos(label_rad)
            label_y = center_y + (radius * 0.65) * math.sin(label_rad)
            
            svg_lines.append(f'<text x="{label_x}" y="{label_y}" class="pie-label" fill="white">{percentage:.1f}%</text>')
            
            start_angle += angle
        
        # Add legend
        legend_y = size + 10
        for i, event_type in enumerate(event_types):
            svg_lines.append(f'<rect x="20" y="{legend_y + i*20}" width="15" height="15" fill="{colors[i % len(colors)]}"/>')
            svg_lines.append(f'<text x="40" y="{legend_y + i*20 + 12}" style="font-size: 12px">{event_type}</text>')
        
        svg_lines.append('</svg>')
        
        # Write SVG file
        with open('pie.svg', 'w') as f:
            f.write('\n'.join(svg_lines))
        print(f"✓ Pie chart saved as pie.svg")
        
        # Display summary
        print(f"\n{'Event Type':<20} {'Count':<15} {'Percentage':<12}")
        print("-" * 47)
        for event_type, count in zip(event_types, counts):
            percentage = (count / total) * 100
            print(f"{event_type:<20} {count:<15,} {percentage:>10.1f}%")
        print("-" * 47)
        print(f"{'TOTAL':<20} {total:<15,} {'100.0%':>10}")
        
        return True
    except Exception as e:
        print(f"✗ Error creating pie chart: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main execution."""
    print("=" * 60)
    print("Exercise 00: American Apple Pie")
    print("=" * 60)
    
    print("\nFetching event type distribution from fusion table...")
    print("-" * 60)
    
    event_types, counts = get_event_type_distribution()
    
    if event_types is None or not event_types:
        print("✗ Failed to retrieve data")
        return False
    
    print(f"✓ Retrieved {len(event_types)} event types\n")
    
    print("Creating pie chart...")
    print("-" * 60 + "\n")
    
    if create_pie_chart(event_types, counts):
        print("\n" + "=" * 60)
        print("✓ Exercise 00 completed successfully!")
        print("=" * 60)
        return True
    else:
        return False

if __name__ == '__main__':
    success = main()
    exit(0 if success else 1)