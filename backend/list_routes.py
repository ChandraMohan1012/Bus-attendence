"""List all Flask routes"""
import sys
sys.path.insert(0, '.')

from app import app

print('\n' + '='*80)
print('REGISTERED FLASK ROUTES')
print('='*80)

routes = []
for rule in app.url_map.iter_rules():
    routes.append({
        'endpoint': rule.endpoint,
        'methods': ','.join(sorted(rule.methods - {'HEAD', 'OPTIONS'})),
        'path': str(rule)
    })

# Sort by path
routes.sort(key=lambda x: x['path'])

print(f'\n{"Path":<50} {"Methods":<20} {"Endpoint":<30}')
print('-'*100)

for route in routes:
    print(f'{route["path"]:<50} {route["methods"]:<20} {route["endpoint"]:<30}')

print('-'*100)
print(f'\nTotal Routes: {len(routes)}')
print('='*80)
