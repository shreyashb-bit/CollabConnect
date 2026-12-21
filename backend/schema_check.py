
from sqlalchemy import inspect
from app.database import engine, Base
import app.models

inspector = inspect(engine)

print("\nMYSQL vs ORM DATA TYPE VALIDATION\n")

for table_name, orm_table in Base.metadata.tables.items():

    print(f"\n{'=' * 50}")
    print("TABLE:", table_name)

    db_columns = inspector.get_columns(table_name)

    for db_column in db_columns:

        column_name = db_column["name"]

        db_type = str(db_column["type"])

        orm_column = orm_table.columns[column_name]

        orm_type = orm_column.type.compile(
            dialect=engine.dialect
        )

        print(f"\nColumn: {column_name}")
        print("MySQL Type:", db_type)
        print("ORM Type:", orm_type)

print("\nDATA TYPE INSPECTION COMPLETED")

engine.dispose()
