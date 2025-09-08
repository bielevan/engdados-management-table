import logging
from typing import List
try:
    from clients import AWSClientFactory
except ImportError:
    from lambda_management_table.clients import AWSClientFactory


logger = logging.getLogger(__name__)


class Table:
    """Class to manage AWS Glue table metadata.
    """

    _database: str = None
    _table: str = None
    _storage_description: dict = None
    _location = None
    _partitions: List[dict]


    def __init__(self, database: str, table: str):
        """Class management table 

        Args:
            database (str): Name of the database.
            table (str): Name of the table.
        """
        self._database = database
        self._table = table
        self.__fetch_table_metadata()
        logger.info(f"Table initialized for {self._database}.{self._table}")


    def get_schema(self) -> str:
        return f"{self._database}.{self._table}"


    def get_location(self) -> str:
        return self._location


    def get_partitions(self) -> List[dict]:
        return self._partitions


    def __fetch_table_metadata(self) -> None:
        """
        Fetches the table metadata from AWS Glue and populates storage_description and location.
        """
        glue_client = AWSClientFactory.get_glue_client()

        try:
            response = glue_client.get_table(
                DatabaseName=self._database, 
                Name=self._table
            )
            table_data = response.get("Table", {})

            # Extract storage description and location
            self._storage_description = table_data.get("StorageDescriptor", {})
            self._location = self._storage_description.get("Location", None)

            # Extract partition keys if available
            partitions = []
            if "PartitionKeys" in table_data:
                for partition in table_data["PartitionKeys"]:
                    partitions.append({
                        "Name": partition["Name"],
                        "Type": partition["Type"]
                    })
            self._partitions = partitions
        except glue_client.exceptions.EntityNotFoundException as error:
            logger.error(f"Table {self._table} in database {self._database} not found.")
            raise error
        except Exception as e:
            logger.error(f"An error occurred while fetching table metadata: {e}")
            raise error