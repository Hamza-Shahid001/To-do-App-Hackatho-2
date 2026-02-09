# Alembic Configuration

This directory contains database migration scripts for Phase 3.

## Usage

### Create a new migration
```bash
alembic revision --autogenerate -m "Description of changes"
```

### Apply migrations
```bash
alembic upgrade head
```

### Rollback migrations
```bash
alembic downgrade -1
```

## Migration Files

Migration files will be created in the `versions/` subdirectory.
