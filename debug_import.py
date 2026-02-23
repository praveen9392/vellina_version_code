import sys
import traceback

print("--- DEBUG START ---")
print(f"Python: {sys.version}")
print(f"Path: {sys.path}")

try:
    print("Phase 1: sys.path update")
    if "." not in sys.path:
        sys.path.append(".")
    
    print("Phase 2: Core imports")
    from app.core.config import settings
    print(f"Settings: {settings.PROJECT_NAME}")
    
    print("Phase 3: Router imports")
    from app.api.routes import auth; print("Auth imported")
    from app.api.routes import admin; print("Admin imported")
    from app.api.routes import client; print("Client imported")
    from app.api.routes import employee; print("Employee imported")
    from app.api.routes import message; print("Message imported")
    
    print("Phase 4: Database imports")
    from app.db.init_db import init_db; print("init_db imported")
    
    print("Phase 5: App Factory")
    from app.main import create_app
    app = create_app()
    print("App instance created")
    
    print("--- SUCCESS ---")
except Exception:
    print("--- FAILURE ---")
    traceback.print_exc()
    sys.exit(1)
