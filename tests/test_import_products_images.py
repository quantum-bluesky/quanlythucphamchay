import tempfile
import unittest
from pathlib import Path

from qltpchay.store import InventoryStore


class ImportProductsImagesTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmpdir.name) / "test.db"
        self.store = InventoryStore(self.db_path)

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_import_products_preserves_list_and_parses_single_quoted_list_string(self):
        img_url_1 = "/images/products/cc141001272641fd8ebc65f2c6d3c3ba.jpg"
        img_url_2 = "/images/products/4b9acb003231459d9ec67999f2711b50.jpg"
        result = self.store.import_master_data(
            "products",
            [
                {
                    "name": "Bánh bao test list",
                    "category": "Đồ chay",
                    "unit": "gói",
                    "price": 45000,
                    "sale_price": 50000,
                    "images": [img_url_1],
                },
                {
                    "name": "Bánh bao test str",
                    "category": "Đồ chay",
                    "unit": "chiếc",
                    "price": 6000,
                    "sale_price": 8000,
                    "images": f"['{img_url_1}', '{img_url_2}']",
                },
            ],
            actor="masteradmin",
        )
        self.assertEqual(result["created"], 2)

        exported = self.store.export_master_data("products")["records"]
        by_name = {r["name"]: r for r in exported}
        self.assertEqual(by_name["Bánh bao test list"]["images"], [img_url_1])
        self.assertEqual(by_name["Bánh bao test str"]["images"], [img_url_1, img_url_2])


if __name__ == "__main__":
    unittest.main()
