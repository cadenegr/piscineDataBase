#!/usr/bin/env python3

"""
Exercise 02: My Beautiful Mustache
Create box plots showing:
1. Item prices box plot (full range: -50 to 300)
2. Item prices box plot (zoomed range: 0 to 12)
3. Average basket price per user box plot (range: 28 to 42)
Plus print price statistics.
"""

import subprocess
import json
import argparse
from datetime import datetime

# Database configuration
DB_USER = 'cadenegr'
DB_NAME = 'piscineds'
DB_PASSWORD = 'mysecretpassword'
DB_HOST = 'localhost'

def get_item_prices(start_date=None, end_date=None):
    """Query fusion table for purchased item prices - using LIMIT for performance."""
    try:
        env_vars = {'PGPASSWORD': DB_PASSWORD}
        
        # Default dates: Oct 2022 - Jan 2023
        if start_date is None:
            start_date = '2022-10-01'
        if end_date is None:
            end_date = '2023-01-31'
        
        # Get a representative sample (50K rows) for box plot visualization
        query = f"""
        SELECT price
        FROM fusion
        WHERE event_type = 'purchase'
          AND event_time >= '{start_date}'
          AND event_time <= '{end_date}'
        ORDER BY RANDOM()
        LIMIT 50000;
        """
        
        result = subprocess.run(
            ['psql', '-U', DB_USER, '-d', DB_NAME, '-h', DB_HOST, '-c', query],
            env={**subprocess.os.environ, **env_vars},
            capture_output=True,
            text=True,
            timeout=120
        )
        
        if result.returncode == 0:
            prices = []
            lines = result.stdout.strip().split('\n')
            
            for line in lines:
                line = line.strip()
                if line and line not in ['price', '-------'] and not line.startswith('('):
                    try:
                        prices.append(float(line))
                    except ValueError:
                        continue
            
            return prices
        else:
            print(f"✗ Error querying database: {result.stderr}")
            return None
    except Exception as e:
        print(f"✗ Error: {e}")
        return None

def get_avg_basket_per_user(start_date=None, end_date=None):
    """Query fusion table for average basket price per user (sampled for performance)."""
    try:
        env_vars = {'PGPASSWORD': DB_PASSWORD}
        
        # Default dates: Oct 2022 - Jan 2023
        if start_date is None:
            start_date = '2022-10-01'
        if end_date is None:
            end_date = '2023-01-31'
        
        # Get random sample of user baskets (up to 5000 users) for performance
        query = f"""
        SELECT SUM(price) as total_per_user
        FROM fusion
        WHERE event_type = 'purchase'
          AND event_time >= '{start_date}'
          AND event_time <= '{end_date}'
        GROUP BY user_id
        ORDER BY RANDOM()
        LIMIT 5000;
        """
        
        result = subprocess.run(
            ['psql', '-U', DB_USER, '-d', DB_NAME, '-h', DB_HOST, '-c', query],
            env={**subprocess.os.environ, **env_vars},
            capture_output=True,
            text=True,
            timeout=120
        )
        
        if result.returncode == 0:
            user_totals = []
            lines = result.stdout.strip().split('\n')
            
            for line in lines:
                line = line.strip()
                if line and line not in ['total_per_user', '-------'] and not line.startswith('('):
                    try:
                        user_totals.append(float(line))
                    except ValueError:
                        continue
            
            return user_totals
        else:
            print(f"✗ Error querying database: {result.stderr}")
            return None
    except Exception as e:
        print(f"✗ Error: {e}")
        return None

def calculate_statistics(data):
    """Calculate mean, median, min, max, Q1, Q2, Q3."""
    import statistics
    
    if not data:
        return None
    
    sorted_data = sorted(data)
    n = len(sorted_data)
    
    stats = {
        'count': len(data),
        'mean': statistics.mean(data),
        'median': statistics.median(data),
        'min': min(data),
        'max': max(data),
        'q1': sorted_data[n // 4],  # 25th percentile
        'q2': sorted_data[n // 2],  # 50th percentile (median)
        'q3': sorted_data[3 * n // 4],  # 75th percentile
        'std': statistics.stdev(data) if len(data) > 1 else 0
    }
    
    return stats

def print_statistics(stats, label="Item Prices"):
    """Print statistics in a nice format."""
    print(f"\n{'='*60}")
    print(f"{label} - Statistics")
    print(f"{'='*60}")
    print(f"Count:      {stats['count']:>15.0f}")
    print(f"Mean:       {stats['mean']:>15.6f}")
    print(f"Std Dev:    {stats['std']:>15.6f}")
    print(f"Min:        {stats['min']:>15.6f}")
    print(f"Q1 (25%):   {stats['q1']:>15.6f}")
    print(f"Median:     {stats['q2']:>15.6f}")
    print(f"Q3 (75%):   {stats['q3']:>15.6f}")
    print(f"Max:        {stats['max']:>15.6f}")
    print(f"{'='*60}\n")

def create_box_plots(item_prices, user_baskets, start_date=None, end_date=None):
    """Create 3 horizontal box plots using matplotlib."""
    try:
        import matplotlib.pyplot as plt
        
        # Create figure with 3 subplots (stacked vertically)
        fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(14, 10))
        
        # Chart 1: Item prices (full range: -50 to 300)
        bp1 = ax1.boxplot(item_prices, vert=False, patch_artist=True,
                          widths=0.6, showfliers=True,
                          boxprops=dict(facecolor='#FF6B6B', alpha=0.7),
                          medianprops=dict(color='darkred', linewidth=2),
                          flierprops=dict(marker='D', markerfacecolor='gray', markersize=6, alpha=0.5))
        ax1.set_xlabel('Price (₳)', fontsize=11, fontweight='bold')
        ax1.set_title('Item Prices - Full Range', fontsize=12, fontweight='bold')
        ax1.set_xlim(-50, 300)
        ax1.grid(True, alpha=0.3, axis='x')
        ax1.set_yticks([])
        
        # Chart 2: Item prices (zoomed range: 0 to 12)
        bp2 = ax2.boxplot(item_prices, vert=False, patch_artist=True,
                          widths=0.6, showfliers=True,
                          boxprops=dict(facecolor='#4ECDC4', alpha=0.7),
                          medianprops=dict(color='darkblue', linewidth=2),
                          flierprops=dict(marker='D', markerfacecolor='gray', markersize=6, alpha=0.5))
        ax2.set_xlabel('Price (₳)', fontsize=11, fontweight='bold')
        ax2.set_title('Item Prices - Zoomed Range', fontsize=12, fontweight='bold')
        ax2.set_xlim(0, 12)
        ax2.grid(True, alpha=0.3, axis='x')
        ax2.set_yticks([])
        
        # Chart 3: Average basket per user (range: 28 to 42)
        bp3 = ax3.boxplot(user_baskets, vert=False, patch_artist=True,
                          widths=0.6, showfliers=True,
                          boxprops=dict(facecolor='#45B7D1', alpha=0.7),
                          medianprops=dict(color='darkblue', linewidth=2),
                          flierprops=dict(marker='D', markerfacecolor='gray', markersize=6, alpha=0.5))
        ax3.set_xlabel('Average Basket Price per User (₳)', fontsize=11, fontweight='bold')
        ax3.set_title('Average Basket Price per User', fontsize=12, fontweight='bold')
        ax3.set_xlim(28, 42)
        ax3.grid(True, alpha=0.3, axis='x')
        ax3.set_yticks([])
        
        # Adjust layout and save
        plt.tight_layout()
        plt.savefig('mustache.png', dpi=300, bbox_inches='tight')
        print(f"✓ Box plots saved as mustache.png")
        
        # Also save as SVG
        plt.savefig('mustache.svg', bbox_inches='tight')
        print(f"✓ Box plots saved as mustache.svg")
        
        return True
    
    except ImportError:
        print("✗ Matplotlib not available")
        return False
    except Exception as e:
        print(f"✗ Error creating box plots: {e}")
        return False

def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(description='Generate box plots for price analysis')
    parser.add_argument('--start-date', type=str, default='2022-10-01',
                       help='Start date (YYYY-MM-DD, default: 2022-10-01)')
    parser.add_argument('--end-date', type=str, default='2023-01-31',
                       help='End date (YYYY-MM-DD, default: 2023-01-31)')
    parser.add_argument('--all-data', action='store_true',
                       help='Use all data (ignores date range)')
    
    args = parser.parse_args()
    
    start_date = None if args.all_data else args.start_date
    end_date = None if args.all_data else args.end_date
    
    print("="*60)
    print("Exercise 02: My Beautiful Mustache")
    print("="*60)
    
    if args.all_data:
        print("Querying all purchase data...\n")
    else:
        print(f"Querying purchase data from {start_date} to {end_date}...\n")
    
    # Get data
    item_prices = get_item_prices(start_date, end_date)
    user_baskets = get_avg_basket_per_user(start_date, end_date)
    
    if item_prices is None or user_baskets is None:
        print("✗ Failed to retrieve data")
        return
    
    # Calculate and print statistics
    item_stats = calculate_statistics(item_prices)
    user_stats = calculate_statistics(user_baskets)
    
    print_statistics(item_stats, "Item Prices")
    print_statistics(user_stats, "Average Basket per User")
    
    # Create box plots
    print("Creating box plots...\n")
    create_box_plots(item_prices, user_baskets, start_date, end_date)
    
    print("="*60)
    print("✓ Exercise 02 completed successfully!")
    print("="*60)

if __name__ == '__main__':
    main()
