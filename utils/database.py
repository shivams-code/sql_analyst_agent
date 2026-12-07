import psycopg2
from psycopg2 import sql


class DatabaseUtil:

    def __init__(self, db_config):
        self.db_config = db_config
        self.connection = None

        try:
            self.connection = psycopg2.connect(**db_config)

        except Exception as e:
            print(f"Error connecting to the database: {e}")


    def schema_details(self, schema_name):

        schema_info_context = f"Database Schema: {schema_name}\n"

        connection = self.connection
        cursor = None

        try:
            if connection is None or connection.closed:
                connection = psycopg2.connect(**self.db_config)
                self.connection = connection

            cursor = connection.cursor()

            # Fetch tables
            cursor.execute(
                """
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = %s;
                """,
                (schema_name,)
            )

            tables_list = cursor.fetchall()

            for table in tables_list:

                table_name = table[0]

                schema_info_context += f"\nTable: {table_name}\n"

                # Fetch columns and datatypes
                cursor.execute(
                    """
                    SELECT column_name, data_type
                    FROM information_schema.columns
                    WHERE table_schema = %s
                    AND table_name = %s;
                    """,
                    (schema_name, table_name)
                )

                column_list = cursor.fetchall()

                for column in column_list:

                    column_name = column[0]
                    data_type = column[1]

                    schema_info_context += (
                        f" Column: {column_name}, "
                        f"Data Type: {data_type}\n"
                    )

                # Fetch sample data using safely composed identifiers
                sample_query = sql.SQL(
                    "SELECT * FROM {}.{} LIMIT 5;"
                ).format(
                    sql.Identifier(schema_name),
                    sql.Identifier(table_name)
                )

                cursor.execute(sample_query)

                sample_data = cursor.fetchall()

                schema_info_context += " Sample Data:\n"

                for row in sample_data:
                    schema_info_context += f"     {row}\n"

        except Exception as e:

            print(f"Error fetching schema details: {e}")

            schema_info_context = (
                f"Error fetching schema details: {e}"
            )

        finally:

            if cursor:
                cursor.close()

            if connection and not connection.closed:
                connection.close()

            self.connection = None

        return schema_info_context


    def execute_sql(self, query):

        connection = self.connection
        cursor = None

        try:

            if connection is None or connection.closed:
                connection = psycopg2.connect(**self.db_config)
                self.connection = connection

            # Basic query allowlist
            normalized_query = query.strip().upper()

            if not (
                normalized_query.startswith("SELECT")
                or normalized_query.startswith("WITH")
            ):
                raise ValueError(
                    "Only SELECT and WITH queries are allowed."
                )

            # Enforce read-only transaction at PostgreSQL level
            connection.set_session(
                readonly=True,
                autocommit=False
            )

            cursor = connection.cursor()

            cursor.execute(query)

            result = cursor.fetchall()

            # Read-only transaction: rollback instead of commit
            connection.rollback()

            return str(result)

        except Exception as e:

            print(f"Error executing query: {e}")

            if connection and not connection.closed:
                connection.rollback()

            return None

        finally:

            if cursor:
                cursor.close()

            if connection and not connection.closed:
                connection.close()

            self.connection = None