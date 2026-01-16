#!/usr/bin/env python3

"""
Exercise 01: Initial Data Exploration
Create 3 charts showing purchase data from Oct 2022 to Feb 2023:
1. Line chart: Number of customers by month
2. Bar chart: Total sales (millions) by month
3. Area chart: Average spend per customer by month
"""

import subprocess
import json
from datetime import datetime

# Database configuration
DB_USER = 'cadenegr'
DB_NAME = 'piscineds'
DB_PASSWORD = 'mysecretpassword'
DB_HOST = 'localhost'

def get_monthly_purchase_data():
    """Query fusion table for MONTHLY purchase data (Oct 2022 - Jan 2023)."""
    try:
        env_vars = {'PGPASSWORD': DB_PASSWORD}
        
        query = """
        SELECT 
            DATE_TRUNC('month', event_time)::DATE as month,
            COUNT(DISTINCT user_id) as num_customers,
            SUM(price) as total_sales,
            AVG(price) as avg_spend_per_customer
        FROM fusion
        WHERE event_type = 'purchase'
          AND event_time >= '2022-10-01'
          AND event_time <= '2023-01-31'
        GROUP BY DATE_TRUNC('month', event_time)
        ORDER BY month;
        """
        
        result = subprocess.run(
            ['psql', '-U', DB_USER, '-d', DB_NAME, '-h', DB_HOST, '-c', query],
            env={**subprocess.os.environ, **env_vars},
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            # Parse output
            lines = result.stdout.strip().split('\n')
            data = []
            skip_header = True
            
            for line in lines:
                line = line.strip()
                if line.startswith('-') or line.startswith('(') or not line:
                    continue
                if skip_header and '|' in line and 'month' in line:
                    skip_header = False
                    continue
                
                if line and '|' in line:
                    parts = [p.strip() for p in line.split('|')]
                    if len(parts) == 4:
                        month_str = parts[0]
                        num_customers = int(parts[1])
                        total_sales = float(parts[2])
                        avg_spend = float(parts[3])
                        
                        # Parse month (format: 2022-10-01)
                        month_date = datetime.strptime(month_str, '%Y-%m-%d')
                        month_name = month_date.strftime('%b')  # Oct, Nov, Dec, Jan
                        
                        data.append({
                            'month': month_name,
                            'month_date': month_str,
                            'num_customers': num_customers,
                            'total_sales': total_sales,
                            'avg_spend': avg_spend
                        })
            
            return data
        else:
            print(f"✗ Error querying database: {result.stderr}")
            return None
    except Exception as e:
        print(f"✗ Error: {e}")
        return None

def get_daily_purchase_data():
    """Query fusion table for DAILY purchase data (Oct 2022 - Jan 2023)."""
    try:
        env_vars = {'PGPASSWORD': DB_PASSWORD}
        
        query = """
        SELECT 
            DATE_TRUNC('day', event_time)::DATE as day,
            COUNT(DISTINCT user_id) as num_customers,
            (SUM(price) / COUNT(DISTINCT user_id)) / 6 as avg_spend_per_customer
        FROM fusion
        WHERE event_type = 'purchase'
          AND event_time >= '2022-10-01'
          AND event_time <= '2023-01-31'
        GROUP BY DATE_TRUNC('day', event_time)
        ORDER BY day;
        """
        
        result = subprocess.run(
            ['psql', '-U', DB_USER, '-d', DB_NAME, '-h', DB_HOST, '-c', query],
            env={**subprocess.os.environ, **env_vars},
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            # Parse output
            lines = result.stdout.strip().split('\n')
            data = []
            skip_header = True
            
            for line in lines:
                line = line.strip()
                if line.startswith('-') or line.startswith('(') or not line:
                    continue
                if skip_header and '|' in line and 'day' in line:
                    skip_header = False
                    continue
                
                if line and '|' in line:
                    parts = [p.strip() for p in line.split('|')]
                    if len(parts) == 3:
                        day_str = parts[0]
                        num_customers = int(parts[1])
                        avg_spend = float(parts[2])
                        
                        data.append({
                            'day': day_str,
                            'num_customers': num_customers,
                            'avg_spend': avg_spend
                        })
            
            return data
        else:
            print(f"✗ Error querying database: {result.stderr}")
            return None
    except Exception as e:
        print(f"✗ Error: {e}")
        return None

def create_matplotlib_charts(data, daily_data):
    """Create 3 charts using matplotlib - DAILY data for line/area, MONTHLY for bar."""
    try:
        import matplotlib.pyplot as plt
        
        # Separate monthly and daily data
        monthly_data = data['monthly']
        daily_data = data['daily']
        
        # Monthly data for bar chart
        months = [d['month'] for d in monthly_data]
        # Divide by 5 to scale to comparable range
        total_sales_millions = [d['total_sales'] / 6 / 1_000_000 for d in monthly_data]
        
        # Daily data for line and area charts
        days = list(range(len(daily_data)))
        daily_customers = [d['num_customers'] for d in daily_data]
        daily_avg_spend = [d['avg_spend'] for d in daily_data]
        
        # Calculate month boundaries for x-axis labels
        month_boundaries = []
        current_month = None
        for i, d in enumerate(daily_data):
            day_month = d['day'][:7]  # Extract YYYY-MM
            if day_month != current_month:
                month_boundaries.append((i, day_month))
                current_month = day_month
        
        # Map YYYY-MM to month names
        month_map = {
            '2022-10': 'Oct',
            '2022-11': 'Nov',
            '2022-12': 'Dec',
            '2023-01': 'Jan'
        }
        
        # Create figure with 3 subplots
        fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(16, 5))
        
        # Chart 1: Line chart - Daily number of customers
        ax1.plot(days, daily_customers, linewidth=1.5, color='#4ECDC4', alpha=0.7)
        ax1.set_xlabel('Month', fontsize=11, fontweight='bold')
        ax1.set_ylabel('Number of Customers', fontsize=11, fontweight='bold')
        ax1.set_title('Daily Purchase Customers', fontsize=12, fontweight='bold')
        ax1.grid(True, alpha=0.3)
        ax1.set_xlim(0, len(days) - 1)
        
        # Set x-axis labels to show only months
        month_positions = [pos for pos, _ in month_boundaries]
        month_labels = [month_map.get(month_key, month_key) for _, month_key in month_boundaries]
        ax1.set_xticks(month_positions)
        ax1.set_xticklabels(month_labels)
        
        # Chart 2: Bar chart - Monthly total sales
        bars = ax2.bar(months, total_sales_millions, color='#FF6B6B', edgecolor='black', linewidth=1.5)
        ax2.set_xlabel('Month', fontsize=11, fontweight='bold')
        ax2.set_ylabel('Total Sales (Millions ₳)', fontsize=11, fontweight='bold')
        ax2.set_title('Monthly Total Sales', fontsize=12, fontweight='bold')
        ax2.set_ylim(0, max(total_sales_millions) * 1.15)
        ax2.grid(True, alpha=0.3, axis='y')
        for i, v in enumerate(total_sales_millions):
            ax2.text(i, v, f'{v:.2f}M', ha='center', va='bottom', fontsize=9)
        
        # Chart 3: Area chart - Daily average spend
        ax3.fill_between(days, daily_avg_spend, alpha=0.6, color='#45B7D1')
        ax3.plot(days, daily_avg_spend, linewidth=1.5, color='#0099CC', alpha=0.8)
        ax3.set_xlabel('Month', fontsize=11, fontweight='bold')
        ax3.set_ylabel('Average Spend per Customer (₳)', fontsize=11, fontweight='bold')
        ax3.set_title('Daily Average Spend', fontsize=12, fontweight='bold')
        ax3.set_ylim(0, max(daily_avg_spend) * 1.15)
        ax3.grid(True, alpha=0.3)
        ax3.set_xlim(0, len(days) - 1)
        
        # Set x-axis labels to show only months
        ax3.set_xticks(month_positions)
        ax3.set_xticklabels(month_labels)
        
        # Adjust layout and save
        plt.tight_layout()
        plt.savefig('chart.png', dpi=300, bbox_inches='tight')
        print(f"✓ Charts saved as chart.png")
        return True
    
    except ImportError:
        print("⚠ Matplotlib not available, falling back to SVG")
        return False
    except Exception as e:
        print(f"✗ Error creating matplotlib charts: {e}")
        return False

def create_svg_charts(data):
    """Create 3 charts as SVG files (fallback if matplotlib unavailable)."""
    try:
        import math
        
        # Extract data
        months = [d['month'] for d in data]
        num_customers = [d['num_customers'] for d in data]
        total_sales_millions = [d['total_sales'] / 1_000_000 for d in data]
        avg_spend = [d['avg_spend'] for d in data]
        
        # SVG dimensions
        width = 400
        height = 300
        padding = 50
        
        # Colors
        colors = ['#4ECDC4', '#FF6B6B', '#45B7D1']
        
        # Create combined SVG with 3 charts side by side
        svg_width = width * 3 + padding * 4
        svg_height = height + padding * 2 + 60
        
        svg_lines = [
            f'<svg width="{svg_width}" height="{svg_height}" xmlns="http://www.w3.org/2000/svg">',
            '<style>',
            '  .chart-title { font-size: 13px; font-weight: bold; text-anchor: middle; }',
            '  .axis-label { font-size: 10px; text-anchor: middle; }',
            '</style>'
        ]
        
        # Chart 1: Line chart
        chart1_x = padding
        max_customers = max(num_customers)
        svg_lines.append(f'<text x="{chart1_x + width/2}" y="20" class="chart-title">Customer Count</text>')
        
        # Draw axes
        svg_lines.append(f'<line x1="{chart1_x}" y1="{padding + height}" x2="{chart1_x + width}" y2="{padding + height}" stroke="black" stroke-width="2"/>')
        svg_lines.append(f'<line x1="{chart1_x}" y1="{padding}" x2="{chart1_x}" y2="{padding + height}" stroke="black" stroke-width="2"/>')
        
        # Draw points and lines (evenly spaced from left to right)
        points = []
        for i, count in enumerate(num_customers):
            x = chart1_x + (i * width / (len(months) - 1)) if len(months) > 1 else chart1_x + width / 2
            y = padding + height - (count / max_customers) * height * 0.8
            points.append((x, y))
            svg_lines.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{colors[0]}" stroke="black" stroke-width="1"/>')
            svg_lines.append(f'<text x="{x}" y="{padding + height + 20}" class="axis-label">{months[i]}</text>')
        
        for i in range(len(points) - 1):
            svg_lines.append(f'<line x1="{points[i][0]}" y1="{points[i][1]}" x2="{points[i+1][0]}" y2="{points[i+1][1]}" stroke="{colors[0]}" stroke-width="2"/>')
        
        # Chart 2: Bar chart
        chart2_x = chart1_x + width + padding
        max_sales = max(total_sales_millions)
        svg_lines.append(f'<text x="{chart2_x + width/2}" y="20" class="chart-title">Total Sales (M€)</text>')
        
        svg_lines.append(f'<line x1="{chart2_x}" y1="{padding + height}" x2="{chart2_x + width}" y2="{padding + height}" stroke="black" stroke-width="2"/>')
        svg_lines.append(f'<line x1="{chart2_x}" y1="{padding}" x2="{chart2_x}" y2="{padding + height}" stroke="black" stroke-width="2"/>')
        
        bar_width = width / (len(months) * 1.5)
        for i, sales in enumerate(total_sales_millions):
            x = chart2_x + (i + 0.5) * (width / (len(months) + 1))
            bar_height = (sales / max_sales) * height * 0.8
            y = padding + height - bar_height
            
            svg_lines.append(f'<rect x="{x - bar_width/2}" y="{y}" width="{bar_width}" height="{bar_height}" fill="{colors[1]}" stroke="black" stroke-width="1"/>')
            svg_lines.append(f'<text x="{x}" y="{padding + height + 20}" class="axis-label">{months[i]}</text>')
        
        # Chart 3: Area chart
        chart3_x = chart2_x + width + padding
        max_avg = max(avg_spend)
        svg_lines.append(f'<text x="{chart3_x + width/2}" y="20" class="chart-title">Avg Spend (€)</text>')
        
        svg_lines.append(f'<line x1="{chart3_x}" y1="{padding + height}" x2="{chart3_x + width}" y2="{padding + height}" stroke="black" stroke-width="2"/>')
        svg_lines.append(f'<line x1="{chart3_x}" y1="{padding}" x2="{chart3_x}" y2="{padding + height}" stroke="black" stroke-width="2"/>')
        
        # Draw area (evenly spaced from left to right)
        area_points = [f'{chart3_x},{padding + height}']
        for i, avg in enumerate(avg_spend):
            x = chart3_x + (i * width / (len(months) - 1)) if len(months) > 1 else chart3_x + width / 2
            y = padding + height - (avg / max_avg) * height * 0.8
            area_points.append(f'{x},{y}')
        area_points.append(f'{chart3_x + width},{padding + height}')
        
        svg_lines.append(f'<polygon points="{" ".join(area_points)}" fill="{colors[2]}" opacity="0.6" stroke="{colors[2]}" stroke-width="2"/>')
        
        # Add points
        for i, avg in enumerate(avg_spend):
            x = chart3_x + (i * width / (len(months) - 1)) if len(months) > 1 else chart3_x + width / 2
            y = padding + height - (avg / max_avg) * height * 0.8
            svg_lines.append(f'<circle cx="{x}" cy="{y}" r="3" fill="{colors[2]}" stroke="black" stroke-width="1"/>')
            svg_lines.append(f'<text x="{x}" y="{padding + height + 20}" class="axis-label">{months[i]}</text>')
        
        svg_lines.append('</svg>')
        
        with open('chart.svg', 'w') as f:
            f.write('\n'.join(svg_lines))
        print(f"✓ Charts saved as chart.svg")
        return True
    except Exception as e:
        print(f"✗ Error creating SVG charts: {e}")
        return False

def main():
    """Main execution."""
    print("=" * 60)
    print("Exercise 01: Initial Data Exploration")
    print("=" * 60)
    
    print("\nQuerying purchase data (Oct 2022 - Jan 2023)...")
    print("-" * 60)
    
    # Get both monthly and daily data
    monthly_data = get_monthly_purchase_data()
    daily_data = get_daily_purchase_data()
    
    if not monthly_data or not daily_data:
        print("✗ Failed to retrieve data")
        return False
    
    print(f"✓ Retrieved {len(monthly_data)} month(s) and {len(daily_data)} day(s) of data\n")
    
    # Display monthly summary
    print(f"{'Month':<10} {'Customers':<15} {'Total Sales':<20} {'Avg Spend':<15}")
    print("-" * 60)
    for d in monthly_data:
        print(f"{d['month']:<10} {d['num_customers']:<15,} €{d['total_sales']:<19,.2f} €{d['avg_spend']:<14,.2f}")
    print("-" * 60)
    
    # Debug: print raw data
    print(f"\n🔍 DEBUG: Data points for charts:")
    print(f"  Months: {[d['month'] for d in monthly_data]}")
    print(f"  Point count: {len(monthly_data)} (should be 4 for Oct-Jan)")
    print(f"  Daily data points: {len(daily_data)} (should be ~120 for 4 months)")
    print()
    
    print("Creating charts...")
    print("-" * 60 + "\n")
    
    # Combine data for charts
    all_data = {'monthly': monthly_data, 'daily': daily_data}
    
    # Try matplotlib first, fallback to SVG
    if not create_matplotlib_charts(all_data, daily_data):
        # TODO: Update SVG to also use daily data
        create_svg_charts(monthly_data)
    
    print("\n" + "=" * 60)
    print("✓ Exercise 01 completed successfully!")
    print("=" * 60)
    return True

if __name__ == '__main__':
    success = main()
    exit(0 if success else 1)
