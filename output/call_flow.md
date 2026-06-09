# Call Flow

## Request Lifecycle
Request
↓
Router: `routers/users.py`
↓
Service: `services/user_service.py`
↓
Database: `database.py`

## Entry Points
- `GET /health` handled by `health_check` in `main.py`
- `GET /users` handled by `users` in `routers/users.py`

## Component Interactions
- `database.py` depends on `config.py`
- `main.py` depends on `routers/users.py`
- `routers/users.py` depends on `auth.py`, `services/user_service.py`
- `services/user_service.py` depends on `database.py`
