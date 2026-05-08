import asyncio
from logging.config import fileConfig
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import pool
from alembic import context

# Импортируем Base и все модели чтобы Alembic их видел
from app.db.base import Base
from app.models.user import User
from app.models.room import Room
from app.models.booking import Booking
from app.models.refresh_token import RefreshToken
from app.models.refund import Refund

# Читаем настройки из alembic.ini
config = context.config

# Логирование
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Говорим Alembic где искать модели
target_metadata = Base.metadata

# Читаем DATABASE_URL из .env вместо alembic.ini
from app.core.config import settings
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)


def do_run_migrations(connection):
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_migrations_online():
    connectable = create_async_engine(settings.DATABASE_URL, poolclass=pool.NullPool)
    
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    
    await connectable.dispose()


def run_migrations_offline():
    url = settings.DATABASE_URL
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())