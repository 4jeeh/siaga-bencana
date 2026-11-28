from fastapi import Request
from sqlalchemy import create_engine, event
from sqlmodel import Session


def make_engine(settings):
    engine = create_engine(
        settings.database_url.get_secret_value(),
        pool_size=5,
        max_overflow=0,
        pool_timeout=5,
        pool_pre_ping=True,
        hide_parameters=True,
        connect_args={"connect_timeout": 10},
    )

    @event.listens_for(engine, "connect")
    def _configure_connection(dbapi_connection, _connection_record):
        with dbapi_connection.cursor() as cursor:
            cursor.execute("SET statement_timeout = 5000")
            cursor.execute("SET TIME ZONE 'UTC'")
        if not dbapi_connection.autocommit:
            dbapi_connection.commit()

    return engine


def get_session(request: Request):
    with Session(request.app.state.engine) as session:
        yield session
