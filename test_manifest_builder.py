from manifest_builder import manifest
m = manifest('api', 'example/image', 8080, 3)
assert m['deployment']['spec']['replicas'] == 3
assert m['service']['spec']['selector'] == {'app': 'api'}
print('Manifest tests passed')
