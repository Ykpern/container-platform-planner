"""Generate multiple validated deployment/service configurations, enforce unique names, count requested replicas and produce an application manifest bundle."""
from app import manifest

def run(data):
    deployments = []
    services = []
    seen = set()
    for app in data['applications']:
        if app['name'] in seen:
            raise ValueError('Duplicate service name')
        seen.add(app['name'])
        m = manifest(app['name'], app['image'], app['port'], app['replicas'])
        deployments.append(m['deployment'])
        services.append(m['service'])
    return {'apiVersion': 'v1', 'kind': 'List', 'items': deployments + services, 'total_replicas': sum((r['spec']['replicas'] for r in deployments)), 'applications': sorted(seen)}
