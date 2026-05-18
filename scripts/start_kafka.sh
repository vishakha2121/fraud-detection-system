#!/bin/bash
# Start Kafka Script - Start Kafka and Zookeeper services

set -e

echo "========================================="
echo "Starting Kafka Services"
echo "========================================="

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Function to check if service is running
is_service_running() {
    nc -z localhost $1 >/dev/null 2>&1
    return $?
}

# Start Zookeeper
start_zookeeper() {
    echo -e "${GREEN}[INFO]${NC} Starting Zookeeper..."
    if is_service_running 2181; then
        echo -e "${YELLOW}[WARN]${NC} Zookeeper already running on port 2181"
    else
        if command -v zookeeper-server-start &>/dev/null; then
            zookeeper-server-start -daemon config/zookeeper.properties
        else
            docker run -d --name fraud-zookeeper -p 2181:2181 confluentinc/cp-zookeeper:7.4.0
        fi
        echo -e "${GREEN}[INFO]${NC} Zookeeper started"
    fi
}

# Start Kafka Broker
start_kafka() {
    echo -e "${GREEN}[INFO]${NC} Starting Kafka Broker..."
    if is_service_running 9092; then
        echo -e "${YELLOW}[WARN]${NC} Kafka already running on port 9092"
    else
        if command -v kafka-server-start &>/dev/null; then
            kafka-server-start -daemon config/server.properties
        else
            docker run -d --name fraud-kafka -p 9092:9092 \
                -e KAFKA_BROKER_ID=1 \
                -e KAFKA_ZOOKEEPER_CONNECT=host.docker.internal:2181 \
                -e KAFKA_ADVERTISED_LISTENERS=PLAINTEXT://localhost:9092 \
                -e KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR=1 \
                confluentinc/cp-kafka:7.4.0
        fi
        echo -e "${GREEN}[INFO]${NC} Kafka broker started"
    fi
}

# Create topics
create_topics() {
    echo -e "${GREEN}[INFO]${NC} Creating Kafka topics..."
    
    sleep 5
    
    # List of topics
    topics=("transactions" "alerts" "risk_scores")
    
    for topic in "${topics[@]}"; do
        if docker exec fraud-kafka kafka-topics --bootstrap-server localhost:9092 --list | grep -q "^$topic$"; then
            echo -e "${YELLOW}[WARN]${NC} Topic '$topic' already exists"
        else
            docker exec fraud-kafka kafka-topics --bootstrap-server localhost:9092 \
                --create --topic "$topic" --partitions 3 --replication-factor 1
            echo -e "${GREEN}[INFO]${NC} Topic '$topic' created"
        fi
    done
}

# Show status
show_status() {
    echo ""
    echo -e "${GREEN}[INFO]${NC} Kafka Services Status:"
    echo "========================================="
    docker ps --filter "name=fraud-kafka" --filter "name=fraud-zookeeper" --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
    echo "========================================="
    
    echo ""
    echo -e "${GREEN}[INFO]${NC} Available Topics:"
    docker exec fraud-kafka kafka-topics --bootstrap-server localhost:9092 --list
}

# Main execution
main() {
    start_zookeeper
    sleep 3
    start_kafka
    sleep 5
    create_topics
    show_status
    
    echo ""
    echo -e "${GREEN}[INFO]${NC} Kafka services started successfully!"
    echo "========================================="
}

# Run main function
main