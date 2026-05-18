#!/bin/bash
# Seed Database Script - Populate database with sample data

set -e

echo "========================================="
echo "Seeding Database with Sample Data"
echo "========================================="

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Seed users
seed_users() {
    echo -e "${GREEN}[INFO]${NC} Seeding users..."
    
    if [ -f "database/seeds/sample_users.sql" ]; then
        PGPASSWORD=postgres123 psql -h localhost -U postgres -d fraud_detection -f database/seeds/sample_users.sql
        echo -e "${GREEN}[INFO]${NC} Users seeded successfully"
    else
        echo -e "${YELLOW}[WARN]${NC} sample_users.sql not found"
    fi
}

# Seed transactions
seed_transactions() {
    echo -e "${GREEN}[INFO]${NC} Seeding transactions..."
    
    if [ -f "database/seeds/sample_transactions.sql" ]; then
        PGPASSWORD=postgres123 psql -h localhost -U postgres -d fraud_detection -f database/seeds/sample_transactions.sql
        echo -e "${GREEN}[INFO]${NC} Transactions seeded successfully"
    else
        echo -e "${YELLOW}[WARN]${NC} sample_transactions.sql not found"
    fi
}

# Show data count
show_counts() {
    echo ""
    echo -e "${GREEN}[INFO]${NC} Database Statistics:"
    echo "========================================="
    PGPASSWORD=postgres123 psql -h localhost -U postgres -d fraud_detection -c "
        SELECT 'Users' as table_name, COUNT(*) as count FROM users
        UNION ALL
        SELECT 'Transactions', COUNT(*) FROM transactions
        UNION ALL
        SELECT 'Alerts', COUNT(*) FROM alerts
        UNION ALL
        SELECT 'Risk Scores', COUNT(*) FROM risk_scores;
    "
    echo "========================================="
}

# Main execution
main() {
    seed_users
    seed_transactions
    show_counts
    
    echo ""
    echo -e "${GREEN}[INFO]${NC} Database seeding completed successfully!"
    echo "========================================="
}

# Run main function
main