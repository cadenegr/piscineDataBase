#!/usr/bin/env python3

"""
Exercise 04: Items Table
Creates the items table and imports data from item.csv
All-in-one script: creates schema + imports data
"""

import os
import subprocess
from pathlib import Path

# Database configuration
DB_USER = 'cadenegr'
DB_NAME = 'piscineds'
DB_PASSWORD = 'mysecretpassword'
DB_HOST = 'localhost'

# Path to items CSV (relative to this script)
SCRIPT_DIR = Path(__file__).parent
ITEMS_CSV = SCRIPT_DIR.parent / 'subject' / 'item' / 'item.csv'

# SQL template to create items table
CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS items (
    -- Data type 1: BIGINT (for large product ID)
    product_id BIGINT NOT NULL,
    
    -- Data type 2: BIGINT (for large category ID)
    -- Allow NULL for missing values
    category_id BIGINT,
    
    -- Data type 3: VARCHAR (for category code with max length)
    category_code VARCHAR(50),
    
    -- Data type 4: TEXT (for brand names)
    brand TEXT
);
"""

def create_table():
    """Create the items table in PostgreSQL."""
    try:
        print("Creating items table...")
        
        env = os.environ.copy()
        env['PGPASSWORD'] = DB_PASSWORD
        
        result = subprocess.run(
            ['psql', '-U', DB_USER, '-d', DB_NAME, '-h', DB_HOST, '-c', CREATE_TABLE_SQL],
            env=env,
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            print("✓ Table 'items' created successfully\n")
            return True
        else:
            print(f"✗ Error creating table: {result.stderr.strip()}")
            return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def import_items_data():
    """Import items.csv data into the items table."""
    try:
        items_csv_str = str(ITEMS_CSV)
        
        print("Importing data from CSV...")
        print(f"CSV file: {items_csv_str}")
        
        # Check if file exists
        if not os.path.exists(items_csv_str):
            print(f"✗ CSV file not found: {items_csv_str}")
            return False
        
        # Get file size
        file_size_mb = os.path.getsize(items_csv_str) / (1024 * 1024)
        print(f"File size: {file_size_mb:.2f} MB\n")
        
        # PostgreSQL \copy command
        import_cmd = f"\\copy items FROM '{items_csv_str}' WITH (FORMAT csv, HEADER true, DELIMITER ',');"
        
        # Run psql command
        env = os.environ.copy()
        env['PGPASSWORD'] = DB_PASSWORD
        
        result = subprocess.run(
            ['psql', '-U', DB_USER, '-d', DB_NAME, '-h', DB_HOST, '-c', import_cmd],
            env=env,
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout
        )
        
        if result.returncode == 0:
            output = result.stderr.strip()
            print(f"✓ Data imported: {output}")
            
            # Verify import
            verify_cmd = "SELECT COUNT(*) as row_count FROM items;"
            result = subprocess.run(
                ['psql', '-U', DB_USER, '-d', DB_NAME, '-h', DB_HOST, '-c', verify_cmd],
                env=env,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                print(f"✓ Verification: {result.stdout.strip()}\n")
            
            return True
        else:
            print(f"✗ Import failed: {result.stderr.strip()}")
            return False
    
    except subprocess.TimeoutExpired:
        print(f"✗ Import timeout - file may be too large")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def main():
    """Main execution function."""
    print("=" * 60)
    print("Exercise 04: Items Table - Create and Import")
    print("=" * 60)
    print()
    
    # Create table
    if not create_table():
        return False
    
    # Import data
    if not import_items_data():
        return False
    
    print("=" * 60)
    print("✓ Exercise 04 completed successfully!")
    print("=" * 60)
    return True

if __name__ == '__main__':
    success = main()
    exit(0 if success else 1)
