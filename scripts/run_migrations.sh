#!/bin/bash
# Run Migrations Script - Apply database migrations

set -e

echo "========================================="
echo "Running Database Migrations"
echo "========================================="

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# Check if database is running
check_database() {
    echo -e "${GREEN}[INFO]${NC} Checking database connection..."
    if command -v pg_isready &>/dev/null; then
        if pg_isready -h localhost -p 5432 -U postgres; then
            echo -e "${GREEN}[INFO]${NC} Database is running"
        else
            echo -e "${RED}[ERROR]${NC} Database is not running"
            exit 1
        fi
    else
        echo -e "${YELLOW}[WARN]${NC} pg_isready not found, skipping check"
    fi
}

# Run SQL migrations
run_sql_migrations() {
    echo -e "${GREEN}[INFO]${NC} Running SQL migrations..."
    
    for migration in database/migrations/*.sql; do
        if [ -f "$migration" ]; then
            echo -e "${GREEN}[INFO]${NC} Applying: $(basename $migration)"
            PGPASSWORD=postgres123 psql -h localhost -U postgres -d fraud_detection -f "$migration"
        fi
    done
    
    echo -e "${GREEN}[INFO]${NC} SQL migrations completed"
}

# Run Alembic migrations
run_alembic_migrations() {
    echo -e "${GREEN}[INFO]${NC} Running Alembic migrations..."
    
    if [ -d "venv" ]; then
        source venv/bin/activate
        cd backend
        alembic upgrade head
        cd ..
        echo -e "${GREEN}[INFO]${NC} Alembic migrations completed"
    else
        echo -e "${YELLOW}[WARN]${NC} Virtual environment not found, skipping Alembic"
    fi
}

# Verify migrations
verify_migrations() {
    echo -e "${GREEN}[INFO]${NC} Verifying migrations..."
    
    PGPASSWORD=postgres123 psql -h localhost -U postgres -d fraud_detection -c "\dt" > /dev/null
    
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}[INFO]${NC} Migrations verified successfully"
    else
        echo -e "${RED}[ERROR]${NC} Migration verification failed"
        exit 1
    fi
}

# Show migration status
show_status() {
    echo ""
    echo -e "${GREEN}[INFO]${NC} Migration Status:"
    echo "========================================="
    PGPASSWORD=postgres123 psql -h localhost -U postgres -d fraud_detection -c "\dt" | head -20
    echo "========================================="
}

# Main execution
main() {
    check_database
    run_sql_migrations
    run_alembic_migrations
    verify_migrations
    show_status
    
    echo ""
    echo -e "${GREEN}[INFO]${NC} Migrations completed successfully!"
    echo "========================================="
}

# Run main function
main