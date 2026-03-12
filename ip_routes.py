#!/usr/bin/env python3
import subprocess
import re
import requests

VM_URL = "http://localhost:8428/api/v1/import/prometheus"

def get_routes():
    result = subprocess.run(['ip', 'route'], capture_output=True, text=True)
    routes = result.stdout.split('\n')

    metrics = []
    for route in routes:
        if not route.strip():
            continue

        match = re.match(
            r'^(?P<destination>\S+)\s+via\s+(?P<gateway>\S+)\s+dev\s+(?P<device>\S+)\s*(?P<extra>.*)$',
            route.strip()
        )

        if match:
            destination = match.group('destination').replace('\\', '\\\\').replace('"', '\\"')
            gateway = match.group('gateway').replace('\\', '\\\\').replace('"', '\\"')
            device = match.group('device').replace('\\', '\\\\').replace('"', '\\"')

            metric = f'ip_route_info{{destination="{destination}",gateway="{gateway}",device="{device}"}} 1'
            metrics.append(metric)

    return '\n'.join(metrics)

def send_to_victoriametrics(metrics):
    while True:
        try:
            response = requests.post(VM_URL, data=metrics, headers={'Content-Type': 'text/plain'})
            print(metrics)
            if response.status_code == 204:
                print("uploaded to VictoriaMetrics")
            else:
                print(f"Error: {response.status_code} - {response.text}")
        except Exception as e:
            print(f"Error sending metrics: {e}")

if __name__ == '__main__':
    metrics = get_routes()
    send_to_victoriametrics(metrics)
