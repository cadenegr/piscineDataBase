#!/usr/bin/env python3

"""
Exercise 01: Customers Table
Dynamically merges all monthly customer data tables into one customers table.
Automatically discovers all data_202*_* tables and creates UNION ALL query.
Future-proof: works with any number of months/years added.
"""

import subprocess
from pathlib import Path

# Database configuration
DB_USER = 'cadenegr'
DB_NAME = 'piscineds'
DB_PASSWORD = 'mysecretpassword'
DB_HOST = 'localhost'

def get_monthly_tables():
    """Query PostgreSQL to find all data_202* tables."""
    try:
        env_vars = {'PGPASSWORD': DB_PASSWORD}
        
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
            env={**subprocess.os.environ, **env_vars},
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            # Parse output to extract table names
            # Skip the header line and empty lines, filter out psql metadata
            lines = result.stdout.strip().split('\n')
            tables = []
            skip_header = True
            for line in lines:
                line = line.strip()
                # Skip header lines (dashes and separators)
                if line.startswith('-') or line.startswith('(') or not line:
                    continue
                # Skip column header line
                if skip_header and line == 'table_name':
                    skip_header = False
                    continue
                if line and line != 'table_name':
                    tables.append(line)
            return sorted(tables)
        else:
            print(f"✗ Error querying tables: {result.stderr.strip()}")
            return []
    except Exception as e:
        print(f"✗ Error: {e}")
        return []

def build_union_query(tables):
    """Build dynamic UNION ALL query from list of tables."""
    if not tables:
        return None
    
    union_parts = []
    for table in tables:
        union_parts.append(f"SELECT * FROM {table}")
    
    query = " UNION ALL ".join(union_parts)
    return query

def create_customers_table(union_query):
    """Create customers table with UNION ALL of all monthly tables."""
    try:
        sql = f"CREATE TABLE customers AS {union_query};"
        
        env_vars = {'PGPASSWORD': DB_PASSWORD}
        
        result = subprocess.run(
            ['psql', '-U', DB_USER, '-d', DB_NAME, '-h', DB_HOST, '-c', sql],
            env={**subprocess.os.environ, **env_vars},
            capture_output=True,
            text=True,
            timeout=600  # 10 minute timeout
        )
        
        if result.returncode == 0:
            # Extract row count from output
            output = result.stdout.strip()
            print(f"✓ Customers table created: {output}")
            return True
        else:
            print(f"✗ Error creating table: {result.stderr.strip()}")
            return False
    
    except subprocess.TimeoutExpired:
        print(f"✗ Query timeout - too much data")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def verify_table():
    """Verify the customers table and get row count."""
    try:
        env_vars = {'PGPASSWORD': DB_PASSWORD}
        
        result = subprocess.run(
            ['psql', '-U', DB_USER, '-d', DB_NAME, '-h', DB_HOST, '-c', 
             "SELECT COUNT(*) FROM customers;"],
            env={**subprocess.os.environ, **env_vars},
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            # Extract count from output
            lines = result.stdout.strip().split('\n')
            if len(lines) >= 3:
                count = lines[2].strip()
                print(f"✓ Verification: {count} rows in customers table")
                return True
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def main():
    """Main execution function."""
    print("=" * 60)
    print("Exercise 01: Customers Table - Dynamic Merge")
    print("=" * 60)
    
    # Discover all monthly tables
    print("\nDiscovering monthly tables...")
    print("-" * 60)
    
    tables = get_monthly_tables()
    
    if not tables:
        print("✗ No monthly tables found")
        return False
    
    print(f"✓ Found {len(tables)} monthly table(s):\n")
    for table in tables:
        print(f"  - {table}")
    
    # Build UNION ALL query
    print("\n" + "-" * 60)
    print("Building UNION ALL query...")
    print("-" * 60)
    
    union_query = build_union_query(tables)
    if not union_query:
        print("✗ Failed to build query")
        return False
    
    print(f"✓ Query built with {len(tables)} tables\n")
    
    # Check if customers table already exists
    print("-" * 60)
    print("Creating customers table...")
    print("-" * 60)
    
    env_vars = {'PGPASSWORD': DB_PASSWORD}
    check_result = subprocess.run(
        ['psql', '-U', DB_USER, '-d', DB_NAME, '-h', DB_HOST, '-c', 
         "DROP TABLE IF EXISTS customers CASCADE;"],
        env={**subprocess.os.environ, **env_vars},
        capture_output=True,
        text=True
    )
    
    if check_result.returncode == 0:
        print("⊘ Dropped existing customers table (if any)\n")
    
    # Create the table
    if not create_customers_table(union_query):
        return False
    
    # Verify
    print("\n" + "-" * 60)
    print("Verifying table...")
    print("-" * 60 + "\n")
    
    if not verify_table():
        return False
    
    print("=" * 60)
    print("✓ Exercise 01 completed successfully!")
    print("=" * 60)
    return True

if __name__ == '__main__':
    success = main()
    exit(0 if success else 1)
