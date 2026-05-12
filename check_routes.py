from app import create_app

app = create_app()

print('All registered routes:')
print('=' * 80)
for rule in sorted(app.url_map.iter_rules(), key=lambda r: str(r)):
    methods = ','.join(sorted(rule.methods - {'OPTIONS', 'HEAD'}))
    route_str = str(rule)
    if 'quiz' in route_str or 'student' in route_str:
        print(f'{route_str:60} {methods}')
