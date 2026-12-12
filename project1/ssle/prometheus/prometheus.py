from prometheus_client import start_http_server, Gauge 
import random
import requests
 
# Create a metric to track health status 
health_metric = Gauge('service_health', 'Health status of the service', ['service', 'alive']) 
#Create services array – these are examples 
SERVICES=['http://ssle-registry:5000/health', 'http://ssle-ingestion:5001/health', 'http://ssle-storage:5002/health', 'http://ssle-analytics:5003/health']

def check_service_health(): 
    for service in SERVICES: 
        health_status = requests.get(service) 
        health_metric.labels(service=service,alive=health_status) 
 
 
if __name__ == '__main__': 
    # Start up the server to expose the metrics. 
    start_http_server(8000) 
    # Simulate health checks periodically 
    while True: 
        check_service_health()
