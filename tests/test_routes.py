import sys
import os
import importlib.util

sys.path.append(os.getcwd())

# Load app.py specifically
file_path = os.path.join(os.getcwd(), 'app.py')
spec = importlib.util.spec_from_file_location("app_module", file_path)
app_module = importlib.util.module_from_spec(spec)
sys.modules["app_module"] = app_module
spec.loader.exec_module(app_module)

app = app_module.app

try:
    print("Successfully imported app from app.py")
    
    with app.test_client() as client:
        routes = [rule.rule for rule in app.url_map.iter_rules()]
        expected_routes = ['/upload', '/files/<path:filename>', '/files', '/log-food', '/analyze-food']
        
        missing = []
        for route in expected_routes:
            if route not in routes:
                missing.append(route)
        
        if missing:
            print(f"Missing routes: {missing}")
            sys.exit(1)
        else:
            print("All expected routes found")
            
except Exception as e:
    print(f"Error: {e}")
    sys.exit(1)
