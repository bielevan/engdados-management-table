import unittest
from extract import Extractor


class TestExtractor(unittest.TestCase):


    def test_extract_infos_to_drop_partition_valid_event(self):
        """Testa a extração de informações de um evento válido."""
        event = {
            "params": "[reproc]-[my_database.my_table]-[2025,09,07]-[true]"
        }
        expected_output = {
            "operation": "reproc",
            "database": "my_database",
            "table": "my_table",
            "partitions": ["2025", "09", "07"],
            "drop_files": True
        }
        result = Extractor.extract_infos_to_drop_partition(event)
        self.assertEqual(result, expected_output)


if __name__ == "__main__":
    unittest.main()