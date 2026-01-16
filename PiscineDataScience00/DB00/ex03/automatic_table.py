#!/usr/bin/env python3

"""
Exercise 03: Automatic table creation
Creates PostgreSQL tables automatically from all CSV files in the customer folder.
Each table is named after the CSV file (without extension).
All tables use the same structure with PostgreSQL-specific data types.
"""

import os
import glob
import subprocess
import sys
import argparse
from pathlib import Path

# Database configuration
DB_USER = 'cadenegr'
DB_NAME = 'piscineds'
DB_PASSWORD = 'mysecretpassword'
DB_HOST = 'localhost'

# Path to customer folder (relative to this script)
SCRIPT_DIR = Path(__file__).parent.parent
DEFAULT_CUSTOMER_FOLDER = SCRIPT_DIR / 'subject' / 'customer'

# SQL template for creating tables (same structure as ex02)
CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS {table_name} (
    event_time TIMESTAMP WITH TIME ZONE NOT NULL,
    event_type VARCHAR(50) NOT NULL,
    product_id BIGINT NOT NULL,
    price NUMERIC(10, 2) NOT NULL,
    user_id BIGINT NOT NULL,
    user_session UUID  -- Allow NULL values for missing session IDs
);
"""

def drop_all_tables():
    """Drop all tables matching data_202* pattern (for clean slate)."""
    try:
        env = os.environ.copy()
        env['PGPASSWORD'] = DB_PASSWORD
        
        # Query to find all tables matching pattern data_202*
        query = """
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = 'public' 
        AND table_name LIKE 'data_202%'
        ORDER BY table_name;
        """
        
        result = subprocess.run(
            ['psql', '-U', DB_USER, '-d', DB_NAME, '-h', DB_HOST, '-c', query],
            env=env,
            capture_output=True,
            text=True
        )
        
        if result.returncode != 0:
            print(f"✗ Error querying tables: {result.stderr.strip()}")
            return False
        
        # Parse table names
        lines = result.stdout.strip().split('\n')
        tables = []
        skip_header = True
        for line in lines:
            line = line.strip()
            if line.startswith('-') or line.startswith('(') or not line:
                continue
            if skip_header and line == 'table_name':
                skip_header = False
                continue
            if line:
                tables.append(line)
        
        if not tables:
            print("ℹ No tables to drop")
            return True
        
        # Confirm deletion
        print(f"Found {len(tables)} table(s) to drop:")
        for table in tables:
            print(f"  - {table}")
        print()
        response = input("Are you sure you want to DROP ALL these tables? (yes/no): ").strip().lower()
        
        if response != 'yes':
            print("✗ Drop operation cancelled")
            return False
        
        # Drop all tables
        drop_sql = f"DROP TABLE IF EXISTS {', '.join(tables)} CASCADE;"
        
        result = subprocess.run(
            ['psql', '-U', DB_USER, '-d', DB_NAME, '-h', DB_HOST, '-c', drop_sql],
            env=env,
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            print(f"✓ Successfully dropped {len(tables)} table(s)\n")
            return True
        else:
            print(f"✗ Error dropping tables: {result.stderr.strip()}")
            return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def get_csv_files(folder_path):
    """Find all CSV files in the given folder."""
    folder_path = str(folder_path)  # Convert Path to string if needed
    csv_files = glob.glob(os.path.join(folder_path, '*.csv'))
    return sorted(csv_files)

def extract_table_name(csv_file):
    """Extract table name from CSV filename (without extension)."""
    filename = os.path.basename(csv_file)
    table_name = os.path.splitext(filename)[0]
    return table_name

def table_has_data(table_name):
    """Check if table already has data."""
    try:
        env = os.environ.copy()
        env['PGPASSWORD'] = DB_PASSWORD
        
        result = subprocess.run(
            ['psql', '-U', DB_USER, '-d', DB_NAME, '-h', DB_HOST, '-c', 
             f"SELECT COUNT(*) FROM {table_name};"],
            env=env,
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            # Extract count from output (format: count\n-----\n  12345\n(1 row))
            lines = result.stdout.strip().split('\n')
            if len(lines) >= 3:
                count = int(lines[2].strip())
                return count > 0
        return False
    except:
        return False

def create_table(table_name):
    """Create a table in PostgreSQL using psql command."""
    try:
        sql = CREATE_TABLE_SQL.format(table_name=table_name)
        
        # Run psql command
        env = os.environ.copy()
        env['PGPASSWORD'] = DB_PASSWORD
        
        result = subprocess.run(
            ['psql', '-U', DB_USER, '-d', DB_NAME, '-h', DB_HOST, '-c', sql],
            env=env,
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            print(f"✓ Table '{table_name}' created successfully")
            return True
        else:
            print(f"✗ Error creating table '{table_name}': {result.stderr.strip()}")
            return False
    except Exception as e:
        print(f"✗ Error creating table '{table_name}': {e}")
        return False

def import_csv_data(csv_file, table_name):
    """Import CSV data into PostgreSQL table using \\copy command."""
    try:
        csv_file = str(csv_file)  # Convert Path to string if needed
        
        # Use \copy (psql's version) instead of COPY to avoid permission issues
        # \copy works for anyone and reads from client side
        import_cmd = f"\\copy {table_name} FROM '{csv_file}' WITH (FORMAT csv, HEADER true, DELIMITER ',');"
        
        # Run psql command with input
        env = os.environ.copy()
        env['PGPASSWORD'] = DB_PASSWORD
        
        result = subprocess.run(
            ['psql', '-U', DB_USER, '-d', DB_NAME, '-h', DB_HOST, '-c', import_cmd],
            env=env,
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout for large files
        )
        
        if result.returncode == 0:
            # Extract row count from output
            output = result.stderr.strip()
            print(f"✓ Data imported into '{table_name}': {output}")
            return True
        else:
            print(f"✗ Error importing data into '{table_name}': {result.stderr.strip()}")
            return False
    except subprocess.TimeoutExpired:
        print(f"✗ Import timeout for '{table_name}' - file may be too large")
        return False
    except Exception as e:
        print(f"✗ Error importing data into '{table_name}': {e}")
        return False

def main():
    """Main execution function."""
    # Parse command-line arguments
    parser = argparse.ArgumentParser(
        description='Automatically create PostgreSQL tables from CSV files',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python3 automatic_table.py                                    # Use default path
  python3 automatic_table.py --drop-all                         # Drop all tables
  python3 automatic_table.py --csv-path /path/to/csvs           # Use custom CSV path
  python3 automatic_table.py --drop-all --csv-path /path/to/csvs # Drop then use custom path
        """
    )
    parser.add_argument('--drop-all', action='store_true', 
                       help='Drop all existing data_202* tables before creating new ones')
    parser.add_argument('--csv-path', type=str, default=None,
                       help='Absolute path to folder containing CSV files (default: DB00/subject/customer/)')
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("Exercise 03: Automatic Table Creation")
    print("=" * 60)
    
    # Determine CSV folder path
    if args.csv_path:
        customer_folder = Path(args.csv_path)
        if not customer_folder.exists():
            print(f"✗ CSV path does not exist: {customer_folder}")
            return False
        print(f"ℹ Using custom CSV path: {customer_folder}\n")
    else:
        customer_folder = DEFAULT_CUSTOMER_FOLDER
        print(f"ℹ Using default CSV path: {customer_folder}\n")
    
    # Handle --drop-all flag
    if args.drop_all:
        print("-" * 60)
        print("Drop All Tables Mode")
        print("-" * 60 + "\n")
        if not drop_all_tables():
            return False
        return
    
    # Find all CSV files
    csv_files = get_csv_files(customer_folder)
    
    if not csv_files:
        print(f"✗ No CSV files found in {CUSTOMER_FOLDER}")
        return
    
    print(f"\nFound {len(csv_files)} CSV file(s):\n")
    for csv_file in csv_files:
        print(f"  - {os.path.basename(csv_file)}")
    
    # Check connection
    print("\n" + "-" * 60)
    print("Checking PostgreSQL connection...")
    print("-" * 60)
    
    env = os.environ.copy()
    env['PGPASSWORD'] = DB_PASSWORD
    
    result = subprocess.run(
        ['psql', '-U', DB_USER, '-d', DB_NAME, '-h', DB_HOST, '-c', 'SELECT 1;'],
        env=env,
        capture_output=True,
        text=True
    )
    
    if result.returncode != 0:
        print(f"✗ Connection failed: {result.stderr.strip()}")
        return
    
    print("✓ Connected to database 'piscineds'\n")
    
    # Create tables for each CSV file
    print("Creating tables...")
    print("-" * 60)
    
    success_count = 0
    csv_files_dict = {}  # Store for later import
    for csv_file in csv_files:
        table_name = extract_table_name(csv_file)
        csv_files_dict[csv_file] = table_name
        if create_table(table_name):
            success_count += 1
    
    print("-" * 60)
    print(f"✓ Successfully created {success_count}/{len(csv_files)} table(s)\n")
    
    # Import CSV data into each table
    print("Importing CSV data...")
    print("-" * 60)
    
    import_count = 0
    skipped_count = 0
    for csv_file, table_name in csv_files_dict.items():
        # Check if table already has data
        if table_has_data(table_name):
            print(f"⊘ Table '{table_name}' already has data, skipping import")
            skipped_count += 1
            continue
        
        # Import if table is empty
        if import_csv_data(csv_file, table_name):
            import_count += 1
    
    # Print summary
    print("-" * 60)
    if skipped_count > 0:
        print(f"\n✓ Successfully imported {import_count}/{len(csv_files)} table(s)")
        print(f"⊘ Skipped {skipped_count} table(s) (already populated)")
    else:
        print(f"\n✓ Successfully imported {import_count}/{len(csv_files)} table(s)")
    print("=" * 60)

if __name__ == '__main__':
    main()
