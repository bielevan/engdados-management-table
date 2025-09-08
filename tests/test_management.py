import unittest
from unittest.mock import patch, MagicMock
try:
    from table_management import TableManagement
except ImportError:
    from lambda_management_table.table_management import TableManagement


class TestTableManagement(unittest.TestCase):


    @patch("lambda_management_table.table_management.AWSClientFactory.get_glue_client")
    def test_drop_partitions_success(self, mock_get_glue_client):
        """Testa o método drop_partitions com sucesso."""
        # Mock do cliente Glue
        mock_glue_client = MagicMock()
        mock_get_glue_client.return_value = mock_glue_client

        # Mock da tabela
        mock_table = MagicMock()
        mock_table.get_schema.return_value = "my_database.my_table"
        mock_table.get_partitions.return_value = [
            {"Name": "ano", "Type": "string"},
            {"Name": "mes", "Type": "string"},
            {"Name": "dia", "Type": "string"}
        ]

        # Configuração
        config = {
            "partitions": ["2025", "09", "07"]
        }

        # Inicializa a classe TableManagement
        table_management = TableManagement(config=config, table=mock_table)

        # Executa o método drop_partitions
        table_management.drop_partitions()

        # Verifica se o método delete_partition foi chamado corretamente
        mock_glue_client.delete_partition.assert_called_once_with(
            DatabaseName="my_database",
            TableName="my_table",
            PartitionValues=["2025", "09", "07"]
        )


    @patch("lambda_management_table.table_management.AWSClientFactory.get_glue_client")
    def test_drop_partitions_invalid_partition_values(self, mock_get_glue_client):
        """Testa o método drop_partitions com valores de partição inválidos."""
        # Mock da tabela
        mock_table = MagicMock()
        mock_table.get_schema.return_value = "my_database.my_table"
        mock_table.get_partitions.return_value = [
            {"Name": "ano", "Type": "string"},
            {"Name": "mes", "Type": "string"},
            {"Name": "dia", "Type": "string"}
        ]

        # Configuração com valores de partição insuficientes
        config = {
            "partitions": ["2025", "09"]
        }

        # Inicializa a classe TableManagement
        table_management = TableManagement(config=config, table=mock_table)

        # Verifica se um ValueError é levantado
        with self.assertRaises(ValueError) as context:
            table_management.drop_partitions()
        self.assertEqual(
            str(context.exception),
            "Mismatch between partition keys (3) and values (2)."
        )


    @patch("lambda_management_table.table_management.wr.athena.repair_table")
    def test_update_partitions_success(self, mock_repair_table):
        """Testa o método update_partitions com sucesso."""
        # Mock da tabela
        mock_table = MagicMock()
        mock_table.get_schema.return_value = "my_database.my_table"

        # Configuração
        config = {}

        # Inicializa a classe TableManagement
        table_management = TableManagement(config=config, table=mock_table)

        # Executa o método update_partitions
        table_management.update_partitions()

        # Verifica se o método repair_table foi chamado corretamente
        mock_repair_table.assert_called_once_with(
            database="my_database",
            table="my_table",
            s3_output="s3://teste/teste",
            workgroup="primary"
        )


    @patch("lambda_management_table.table_management.wr.s3.delete_objects")
    def test_delete_files_success(self, mock_delete_objects):
        """Testa o método delete_files com sucesso."""
        # Mock da tabela
        mock_table = MagicMock()
        mock_table.get_location.return_value = "s3://my-bucket/my-table/"
        mock_table.get_partitions.return_value = [
            {"Name": "ano", "Type": "string"},
            {"Name": "mes", "Type": "string"},
            {"Name": "dia", "Type": "string"}
        ]

        # Configuração
        config = {
            "partitions": ["2025", "09", "07"]
        }

        # Inicializa a classe TableManagement
        table_management = TableManagement(config=config, table=mock_table)

        # Executa o método delete_files
        table_management.delete_files()

        # Verifica se o método delete_objects foi chamado corretamente
        mock_delete_objects.assert_called_once_with(
            path="s3://my-bucket/my-table/ano=2025/mes=09/dia=07/",
            use_threads=True
        )


    @patch("lambda_management_table.table_management.wr.s3.delete_objects")
    def test_delete_files_error(self, mock_delete_objects):
        """Testa o método delete_files com erro."""
        # Mock da tabela
        mock_table = MagicMock()
        mock_table.get_location.return_value = "s3://my-bucket/my-table/"
        mock_table.get_partitions.return_value = [
            {"Name": "ano", "Type": "string"},
            {"Name": "mes", "Type": "string"},
            {"Name": "dia", "Type": "string"}
        ]

        # Configuração
        config = {
            "partitions": ["2025", "09", "07"]
        }

        # Simula um erro no método delete_objects
        mock_delete_objects.side_effect = Exception("Error deleting files")

        # Inicializa a classe TableManagement
        table_management = TableManagement(config=config, table=mock_table)

        # Verifica se um RuntimeError é levantado
        with self.assertRaises(RuntimeError) as context:
            table_management.delete_files()
        self.assertIn("Error deleting files", str(context.exception))


if __name__ == "__main__":
    unittest.main()