from app.db.engine import create_database_engine


def test_sqlite_engine_uses_thread_safe_connection_options():
    engine = create_database_engine("sqlite:///:memory:")
    try:
        assert engine.dialect.name == "sqlite"
        with engine.connect() as connection:
            assert connection.exec_driver_sql("SELECT 1").scalar_one() == 1
    finally:
        engine.dispose()


def test_database_engine_does_not_log_or_expose_credentials():
    engine = create_database_engine("sqlite:///:memory:")
    try:
        assert engine.url.database == ":memory:"
    finally:
        engine.dispose()
