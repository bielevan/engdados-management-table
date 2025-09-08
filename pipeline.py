try:
    from table_management import TableManagement
    from table import Table
    from extract import Extractor
except ImportError:
    from lambda_management_table.table_management import TableManagement
    from lambda_management_table.table import Table
    from lambda_management_table.extract import Extractor
from typing import Dict
import logging


logger = logging.getLogger(__name__)


class Pipeline:


    def __init__(self, event: Dict[str, any]):
        """Pipeline to manage AWS Glue table operations

        Args:
            event (Dict[str, any]): Event data containing operation parameters
        """
        self._event = event
        logger.info("Pipeline initialized with event: %s", self._event)
        self.extracted_info = Extractor.extract_infos_to_drop_partition(self._event)


    def run(self) -> None:
        """Run the pipeline to manage AWS Glue table operations"""
        try:
            # Initialize Table instance
            table = Table(
                database=self.extracted_info["database"],
                table=self.extracted_info["table"]
            )

            # Initialize ManagementTable instance
            table_management = TableManagement(
                config=self.extracted_info,
                table=table
            )

            if self.extracted_info["operation"] == "reproc":
                table_management.drop_partitions()
                table_management.delete_files()
            
            elif self.extracted_info["operation"] == "msck":
                table_management.update_partitions()
            
            elif self.extracted_info["operation"] == "drop":
                table_management.drop_partitions()
            
            else:
                raise ValueError(f"Unsupported operation: {self.extracted_info['operation']}")
             
            logger.info("Running operation: %s on table: %s with succesful", self.extracted_info["operation"], table.get_schema())
        except Exception as e:
            logger.error("Error running the pipeline: %s", e)
            raise e