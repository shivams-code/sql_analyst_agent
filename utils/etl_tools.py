import os
import requests
import pandas as pd
from pathlib import Path

class ETLTools:

    def __init__(self):
        pass


    def extract_load(self, url:str, output_folder:str, format:str):
        """
        This tool extracts the data from the API (url) and loads it into the desired location (destination).

        Args:
            url (str): The API endpoint from which to extract data.
            output_folder (str): The folder where the extracted data will be saved.

        Returns:
            str: A message indicating the success or failure of the operation.

        """

        project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
        output_folder = os.path.join(project_root, output_folder)

        try:
            response = requests.get(url)
            response.raise_for_status()
            data = response.json()

            filename = os.path.join(output_folder, f"extracted data.{format}")
            os.makedirs(output_folder, exist_ok=True)

            df = pd.json_normalize(data['results'])
            if format == "csv":
                df.to_csv(filename, index=False)
            elif format == "json":
                df.to_json(filename, orient="records", lines=True)
            elif format == "parquet":
                df.to_parquet(filename, index=False)
            else:
                return f"Unsupported format: {format}"

            return f"Data successfully extracted and saved to {filename}"
        except requests.exceptions.RequestException as e:
            return f"Failed to extract data: {e}"


    def transform_load_context(self, file_path:str):
        """
        This tool transforms the data from the specified file and loads it into the
        desired location (output_folder).

        Args:
            file_path (str): The path to the file containing the data to be transformed.
            output_folder (str): The folder where the transformed data will be saved.
            output_format (str): The format in which to save the transformed data (csv, json, parquet).
        Returns:
            str: A message indicating the success or failure of the operation.
        """

        file_extension = os.path.splitext(file_path)[1].lower()
        if file_extension == ".csv":
            project_root = Path(__file__).resolve().parent.parent

            file_path = Path(file_path)

            if not file_path.is_absolute():
                file_path = project_root / "data" / file_path
            df = pd.read_csv(file_path)
        elif file_extension == ".json":
            df = pd.read_json(file_path, lines=True)
        elif file_extension == ".parquet":
            df = pd.read_parquet(file_path)
        else:
            return f"Unsupported file format: {file_extension}"

        top_3_rows = str(df.head(3))

        return top_3_rows


    def execute_transformations(
        self,
        file_path: str,
        operations: list,
        output_folder: str,
        output_format: str
    ):
        """Apply predefined Pandas transformations without executing Python code."""

        project_root = Path(__file__).resolve().parent.parent
        data_dir = (project_root / "data").resolve()

        try:
            # Load source file safely
            file_path = Path(file_path)

            if not file_path.is_absolute():
                file_path = data_dir / file_path

            file_path = file_path.resolve()

            if not file_path.is_relative_to(data_dir):
                return "Error: Input must be inside the data directory."

            if file_path.suffix.lower() == ".csv":
                df = pd.read_csv(file_path)
            elif file_path.suffix.lower() == ".json":
                df = pd.read_json(file_path, lines=True)
            elif file_path.suffix.lower() == ".parquet":
                df = pd.read_parquet(file_path)
            else:
                return "Error: Unsupported input format."

            # Apply predefined operations
            for operation in operations:

                if operation["type"] == "filter":
                    column = operation["column"]

                    if column not in df.columns:
                        return f"Error: Column '{column}' not found."

                    if operation["operator"] == "eq":
                        df = df[df[column] == operation["value"]]

                    elif operation["operator"] == "contains":
                        df = df[
                            df[column].astype(str).str.contains(
                                str(operation["value"]),
                                case=False,
                                na=False,
                                regex=False
                            )
                        ]

                    else:
                        return "Error: Unsupported filter operator."

                elif operation["type"] == "select":
                    columns = operation["columns"]

                    if not all(column in df.columns for column in columns):
                        return "Error: Invalid column selection."

                    df = df[columns]

                elif operation["type"] == "sort":
                    column = operation["column"]

                    if column not in df.columns:
                        return f"Error: Column '{column}' not found."

                    df = df.sort_values(
                        column,
                        ascending=operation.get("ascending", True)
                    )

                elif operation["type"] == "dropna":
                    columns = operation["columns"]

                    if not all(column in df.columns for column in columns):
                        return "Error: Invalid columns for dropna."

                    df = df.dropna(subset=columns)

                else:
                    return f"Error: Unsupported operation '{operation['type']}'."

            # Restrict output directory
            output_folder = Path(output_folder)

            if not output_folder.is_absolute():
                output_folder = project_root / output_folder

            output_folder = output_folder.resolve()
            allowed_folder = (data_dir / "transform").resolve()

            if not output_folder.is_relative_to(allowed_folder):
                return "Error: Output must be inside data/transform."

            if output_format not in {"csv", "json", "parquet"}:
                return "Error: Unsupported output format."

            output_folder.mkdir(parents=True, exist_ok=True)

            output_file = output_folder / f"transformed_data.{output_format}"

            if output_format == "csv":
                df.to_csv(output_file, index=False)

            elif output_format == "json":
                df.to_json(output_file, orient="records", lines=True)

            elif output_format == "parquet":
                df.to_parquet(output_file, index=False)

            return (
                f"Transformation successful!\n"
                f"Rows: {len(df)}\n"
                f"Saved to: {output_file}"
            )

        except Exception as e:
            return f"Transformation failed: {e}"


if __name__ == "__main__":
    obj = ETLTools()
    path = "D:\\PROJECTS\\SQL_ANALYST_AGENT\\data\\extract\\extracted data.csv"
    print(obj.transform_load_context(path))

