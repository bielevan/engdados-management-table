import boto3
import logging
import awswrangler as wr
from typing import Dict
try:
    from clients import AWSClientFactory
    from table import Table
except ImportError:
    from lambda_management_table.clients import AWSClientFactory
    from lambda_management_table.table import Table


logger = logging.getLogger(__name__)


class TableManagement:
    """Class to manage AWS Glue table

    Args:
        config (Dict[str, any]): Configuration dictionary with parameters for table management
        table (Table): Instance of Table class.

    Methods:
        drop_partitions(partitions: list, drop_files: bool) -> None:
            Drop specified partitions from the table
        
        update_partitions() -> None:
            Update table partitions using MSCK REPAIR TABLE
        
        delete_files() -> None:
            Delete files associated with the table partitions
    """
    _config: Dict[str, any] = None
    _table: Table = None


    def __init__(self, config: Dict[str, any], table: Table):
        """Gerencia tabela no Glue Catalog

        Args:
            config (Dict[str, any]): Configuration dictionary
            table (Table): Instance of Table class
        """
        self._config = config
        self._table = table
        logger.info("ManagementTable initialized for table: %s", self._table.get_schema())


    def drop_partitions(self) -> Dict[any, any]:
        """
        Drop a partition from the AWS Glue table.

        Validates the partition values and types before attempting to drop the partition.

        Raises:
            ValueError: If the number of partition values does not match the number of partition keys.
            TypeError: If a partition value cannot be converted to the required type.
            RuntimeError: If an error occurs while dropping the partition.
        """
        glue_client = AWSClientFactory.get_glue_client()

        # Retrieve partition keys and values
        partition_keys = self._table.get_partitions()
        partition_values = self._config.get("partitions", [])

        # Validate the number of partition values
        if len(partition_keys) != len(partition_values):
            raise ValueError(
                f"Mismatch between partition keys ({len(partition_keys)}) and values ({len(partition_values)})."
            )

        # Convert partition values to the correct types
        converted_values = []
        for i, key in enumerate(partition_keys):
            partition_name = key["Name"]
            partition_type = key["Type"]
            value = partition_values[i]

            try:
                if partition_type == "string" or partition_type == "varchar" or partition_type == "char" or partition_type == "str":
                    converted_values.append(value)
                elif partition_type == "int" or partition_type == "integer":
                    converted_values.append(int(value))
                elif partition_type == "float" or partition_type == "double":
                    converted_values.append(float(value))
                else:
                    raise TypeError(f"Unsupported partition type: {partition_type}")
            except ValueError:
                raise TypeError(
                    f"Invalid value for partition '{partition_name}' of type '{partition_type}': {value}"
                )

        # Attempt to drop the partition
        try:
            response = glue_client.delete_partition(
                DatabaseName=self._table.get_schema().split(".")[0],
                TableName=self._table.get_schema().split(".")[1],
                PartitionValues=converted_values
            )
            logger.info(
                "Successfully dropped partition with values: %s", converted_values
            )
            return response
        except Exception as e:
            raise RuntimeError(
                f"Error dropping partition with values {converted_values}: {str(e)}"
            )


    def update_partitions(self) -> None:
        """
        Execute MSCK REPAIR TABLE on the table to update all partitions using awswrangler.

        This function ensures that the table's metadata is synchronized with the underlying data.

        Raises:
            RuntimeError: If an error occurs while repairing the table.
        """
        try:
            database_name = self._table.get_schema().split(".")[0]
            table_name = self._table.get_schema().split(".")[1]

            # Execute MSCK REPAIR TABLE using awswrangler
            wr.athena.repair_table(
                database=database_name, 
                table=table_name,
                s3_output="s3://teste/teste",
                workgroup="primary"
            )
            logger.info("Successfully repaired table partitions for table: %s", table_name)

        except Exception as e:
            raise RuntimeError(f"Error repairing table partitions: {str(e)}")


    def delete_files(self) -> None:
        """_summary_
        """
        try:
            location = self._table.get_location()
            for i, partition in enumerate(self._table.get_partitions()):
                location += f"{partition['Name']}={self._config.get('partitions', [])[i]}/"
            logger.info("Deleting files at location: %s", location)
            wr.s3.delete_objects(
                path=location,
                use_threads=True
            )
            logger.info("Successfully deleted files at location: %s", location)
        except Exception as e:
            raise RuntimeError(f"Error deleting files at location {location}: {str(e)}")


    def start_statistics_columns(self) -> None:
        """
        Start column statistics computation for the table using AWS Glue.

        This function initiates the computation of column statistics, which can help optimize query performance.

        Raises:
            RuntimeError: If an error occurs while starting the statistics computation.
        """
        glue_client = AWSClientFactory.get_glue_client()
        try:
            response = glue_client.start_column_statistics_computation(
                DatabaseName=self._table.get_schema().split(".")[0],
                TableName=self._table.get_schema().split(".")[1]
            )
            logger.info("Started column statistics computation for table: %s", self._table.get_schema())
            return response
        except Exception as e:
            raise RuntimeError(f"Error starting column statistics computation: {str(e)}")