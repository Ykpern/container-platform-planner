"""Generate multiple validated deployment/service configurations, enforce unique names, count requested replicas and produce an application manifest bundle."""
from manifest_builder import manifest

def base_run(data):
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


from bin_packing import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
