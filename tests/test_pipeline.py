import unittest
from unittest.mock import patch, MagicMock
try:
    from pipeline import Pipeline
except ImportError:
    from lambda_management_table.pipeline import Pipeline


class TestPipeline(unittest.TestCase):


    @patch("lambda_management_table.pipeline.Extractor.extract_infos_to_drop_partition")
    @patch("lambda_management_table.pipeline.Table")
    @patch("lambda_management_table.pipeline.TableManagement")
    def test_pipeline_reproc_operation(self, mock_table_management, mock_table, mock_extractor):
        """Testa a execução da operação 'reproc' na pipeline."""
        # Mock do evento
        event = {
            "params": "[reproc]-[my_database.my_table]-[2025,09,07]-[true]"
        }

        # Mock do retorno do Extractor
        mock_extractor.return_value = {
            "operation": "reproc",
            "database": "my_database",
            "table": "my_table",
            "partitions": ["2025", "09", "07"],
            "drop_files": True
        }

        # Mock do TableManagement
        mock_table_management_instance = MagicMock()
        mock_table_management.return_value = mock_table_management_instance

        # Inicializa e executa a pipeline
        pipeline = Pipeline(event)
        pipeline.run()

        # Verifica se os métodos corretos foram chamados
        mock_table.assert_called_once_with(database="my_database", table="my_table")
        mock_table_management.assert_called_once_with(
            config=mock_extractor.return_value,
            table=mock_table.return_value
        )
        mock_table_management_instance.drop_partitions.assert_called_once()
        mock_table_management_instance.delete_files.assert_called_once()


    @patch("lambda_management_table.pipeline.Extractor.extract_infos_to_drop_partition")
    @patch("lambda_management_table.pipeline.Table")
    @patch("lambda_management_table.pipeline.TableManagement")
    def test_pipeline_msck_operation(self, mock_table_management, mock_table, mock_extractor):
        """Testa a execução da operação 'msck' na pipeline."""
        # Mock do evento
        event = {
            "params": "[msck]-[my_database.my_table]-[]-[false]"
        }

        # Mock do retorno do Extractor
        mock_extractor.return_value = {
            "operation": "msck",
            "database": "my_database",
            "table": "my_table",
            "partitions": [],
            "drop_files": False
        }

        # Mock do TableManagement
        mock_table_management_instance = MagicMock()
        mock_table_management.return_value = mock_table_management_instance

        # Inicializa e executa a pipeline
        pipeline = Pipeline(event)
        pipeline.run()

        # Verifica se os métodos corretos foram chamados
        mock_table.assert_called_once_with(database="my_database", table="my_table")
        mock_table_management.assert_called_once_with(
            config=mock_extractor.return_value,
            table=mock_table.return_value
        )
        mock_table_management_instance.update_partitions.assert_called_once()

    @patch("lambda_management_table.pipeline.Extractor.extract_infos_to_drop_partition")
    @patch("lambda_management_table.pipeline.Table")
    @patch("lambda_management_table.pipeline.TableManagement")
    def test_pipeline_drop_operation(self, mock_table_management, mock_table, mock_extractor):
        """Testa a execução da operação 'drop' na pipeline."""
        # Mock do evento
        event = {
            "params": "[drop]-[my_database.my_table]-[2025,09,07]-[false]"
        }

        # Mock do retorno do Extractor
        mock_extractor.return_value = {
            "operation": "drop",
            "database": "my_database",
            "table": "my_table",
            "partitions": ["2025", "09", "07"],
            "drop_files": False
        }

        # Mock do TableManagement
        mock_table_management_instance = MagicMock()
        mock_table_management.return_value = mock_table_management_instance

        # Inicializa e executa a pipeline
        pipeline = Pipeline(event)
        pipeline.run()

        # Verifica se os métodos corretos foram chamados
        mock_table.assert_called_once_with(database="my_database", table="my_table")
        mock_table_management.assert_called_once_with(
            config=mock_extractor.return_value,
            table=mock_table.return_value
        )
        mock_table_management_instance.drop_partitions.assert_called_once()


if __name__ == "__main__":
    unittest.main()