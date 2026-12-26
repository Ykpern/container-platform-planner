def manifest(name, image, port, replicas):
    if not name or not image or (not 1 <= port <= 65535) or (replicas < 1):
        raise ValueError('Invalid app configuration')
    labels = {'app': name}
    deploy = {'apiVersion': 'apps/v1', 'kind': 'Deployment', 'metadata': {'name': name}, 'spec': {'replicas': replicas, 'selector': {'matchLabels': labels}, 'template': {'metadata': {'labels': labels}, 'spec': {'containers': [{'name': name, 'image': image, 'ports': [{'containerPort': port}]}]}}}}
    service = {'apiVersion': 'v1', 'kind': 'Service', 'metadata': {'name': name}, 'spec': {'selector': labels, 'ports': [{'port': port, 'targetPort': port}]}}
    return {'deployment': deploy, 'service': service}
if __name__ == '__main__':
    import json
    print(json.dumps(manifest('demo', 'nginx:alpine', 8080, 2), indent=2))
