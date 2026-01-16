#!/bin/bash

# Exercise 00: Create PostgreSQL Database
# This script sets up a PostgreSQL database with user credentials
# Database: piscineds
# User: cadenegr
# Password: mysecretpassword

set -e

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
DB_NAME="piscineds"
DB_USER="cadenegr"
DB_PASSWORD="mysecretpassword"
POSTGRES_USER="postgres"

echo -e "${YELLOW}[*] Starting PostgreSQL database setup...${NC}"

# Check if PostgreSQL is running
if ! command -v psql &> /dev/null; then
    echo -e "${RED}[ERROR] PostgreSQL is not installed or psql is not in PATH${NC}"
    exit 1
fi

# Check PostgreSQL service is running
if ! pg_isready -h localhost > /dev/null 2>&1; then
    echo -e "${RED}[ERROR] PostgreSQL service is not running${NC}"
    exit 1
fi

echo -e "${GREEN}[✓] PostgreSQL is running${NC}"

# Drop existing database if it exists (optional, comment out to preserve data)
# echo -e "${YELLOW}[*] Dropping existing database if it exists...${NC}"
# sudo -u $POSTGRES_USER psql -c "DROP DATABASE IF EXISTS $DB_NAME;" 2>/dev/null || true

# Create or alter the database user
echo -e "${YELLOW}[*] Setting up database user '$DB_USER'...${NC}"
# Try to create the user, if it already exists, just alter the password
sudo -u $POSTGRES_USER psql -c "CREATE USER $DB_USER WITH PASSWORD '$DB_PASSWORD';" 2>/dev/null || \
sudo -u $POSTGRES_USER psql -c "ALTER USER $DB_USER WITH PASSWORD '$DB_PASSWORD';"
echo -e "${GREEN}[✓] User '$DB_USER' ready${NC}"

# Create the database
echo -e "${YELLOW}[*] Creating database '$DB_NAME'...${NC}"
sudo -u $POSTGRES_USER createdb -O $DB_USER $DB_NAME
echo -e "${GREEN}[✓] Database '$DB_NAME' created${NC}"

# Grant all privileges on the database to the user
echo -e "${YELLOW}[*] Granting privileges...${NC}"
sudo -u $POSTGRES_USER psql -c "GRANT ALL PRIVILEGES ON DATABASE $DB_NAME TO $DB_USER;"
echo -e "${GREEN}[✓] Privileges granted${NC}"

# Test connection
echo -e "${YELLOW}[*] Testing database connection...${NC}"
if PGPASSWORD=$DB_PASSWORD psql -U $DB_USER -d $DB_NAME -h localhost -c "\q" 2>/dev/null; then
    echo -e "${GREEN}[✓] Connection test successful!${NC}"
else
    echo -e "${RED}[ERROR] Connection test failed${NC}"
    exit 1
fi

echo -e "${GREEN}[✓] PostgreSQL database setup completed successfully!${NC}"
echo -e "${YELLOW}[*] Connection command:${NC}"
echo -e "    psql -U $DB_USER -d $DB_NAME -h localhost -W"
echo -e "${YELLOW}[*] Password: $DB_PASSWORD${NC}"
