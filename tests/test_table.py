import unittest
from unittest.mock import patch, MagicMock
try:
    from table import Table
except ImportError:
    from lambda_management_table.table import Table


class TestTable(unittest.TestCase):


    @patch("lambda_management_table.table.AWSClientFactory.get_glue_client")
    def test_initialize_table_success(self, mock_get_glue_client):
        """Testa a inicialização da classe Table com sucesso."""
        # Mock do cliente Glue
        mock_glue_client = MagicMock()
        mock_glue_client.get_table.return_value = {
            "Table": {
                "StorageDescriptor": {
                    "Location": "s3://my-bucket/my-table/"
                },
                "PartitionKeys": [
                    {"Name": "ano", "Type": "string"},
                    {"Name": "mes", "Type": "string"},
                    {"Name": "dia", "Type": "string"}
                ]
            }
        }
        mock_get_glue_client.return_value = mock_glue_client

        # Inicializa a classe Table
        table = Table(database="my_database", table="my_table")

        # Verifica os atributos
        self.assertEqual(table.get_schema(), "my_database.my_table")
        self.assertEqual(table.get_location(), "s3://my-bucket/my-table/")


    @patch("lambda_management_table.table.AWSClientFactory.get_glue_client")
    def test_get_schema(self, mock_get_glue_client):
        """Testa o método get_schema."""
        # Mock do cliente Glue
        mock_glue_client = MagicMock()
        mock_glue_client.get_table.return_value = {
            "Table": {
                "StorageDescriptor": {
                    "Location": "s3://my-bucket/my-table/"
                },
                "PartitionKeys": []
            }
        }
        mock_get_glue_client.return_value = mock_glue_client

        # Inicializa a classe Table
        table = Table(database="my_database", table="my_table")

        # Verifica o schema
        self.assertEqual(table.get_schema(), "my_database.my_table")


    @patch("lambda_management_table.table.AWSClientFactory.get_glue_client")
    def test_get_location(self, mock_get_glue_client):
        """Testa o método get_location."""
        # Mock do cliente Glue
        mock_glue_client = MagicMock()

        # Mock da resposta do Glue
        mock_glue_client.get_table.return_value = {
            "Table": {
                "StorageDescriptor": {
                    "Location": "s3://my-bucket/my-table/"
                },
                "PartitionKeys": []
            }
        }
        mock_get_glue_client.return_value = mock_glue_client

        # Inicializa a classe Table
        table = Table(database="my_database", table="my_table")

        # Verifica a localização
        self.assertEqual(table.get_location(), "s3://my-bucket/my-table/")


    @patch("lambda_management_table.table.AWSClientFactory.get_glue_client")
    def test_get_partitions(self, mock_get_glue_client):
        """Testa o método get_partitions."""
        # Mock do cliente Glue
        mock_glue_client = MagicMock()

        # Mock da resposta do Glue
        mock_glue_client.get_table.return_value = {
            "Table": {
                "StorageDescriptor": {
                    "Location": "s3://my-bucket/my-table/"
                },
                "PartitionKeys": [
                    {"Name": "ano", "Type": "string"},
                    {"Name": "mes", "Type": "string"},
                    {"Name": "dia", "Type": "string"}
                ]
            }
        }
        mock_get_glue_client.return_value = mock_glue_client


        # Inicializa a classe Table
        table = Table(database="my_database", table="my_table")

        # Verifica as partições
        self.assertEqual(
            table.get_partitions(),
            [
                {"Name": "ano", "Type": "string"},
                {"Name": "mes", "Type": "string"},
                {"Name": "dia", "Type": "string"}
            ]
        )


if __name__ == "__main__":
    unittest.main()