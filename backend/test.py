
from sqlalchemy import text
from app.database import engine

try:
    with engine.connect() as connection:

        result = connection.execute(
            text("SELECT DATABASE()")
        )

        database_name = result.scalar()

        print("Database Connected Successfully!")
        print("Database Name:", database_name)

except Exception as e:

    print("Database Connection Failed!")
    print("Error:", e)

finally:
    engine.dispose()
