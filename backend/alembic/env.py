"""Alembic environment configuration."""
from logging.config import fileConfig

from sqlalchemy import pool

from alembic import context
from app.config import settings
from app.core.database import Base
from app.core.models import *  # Import all models to ensure they're registered


# this is the Alembic Config object
config = context.config
config.set_main_option("sqlalchemy.url", settings.database_url_sync)

# Interpret the config file for Python logging.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# add your model's MetaData object here
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    """Run async migrations."""
    connectable = config.get_section(config.config_ini_section, {})
    connectable["url"] = settings.database_url_sync
    connectable["poolclass"] = pool.NullPool

    with context.begin_transaction():
        context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    import asyncio
    asyncio.run(run_async_migrations())
