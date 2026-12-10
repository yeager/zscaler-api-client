import base64
import hashlib
import json
import tempfile
import unittest
import zipfile
import zlib
from pathlib import Path

from scripts import automation_hub_source as source
from scripts import update_api_catalog as builder


class PublishedContractTests(unittest.TestCase):
    def test_published_routes_accept_minified_scientific_notation_module_ids(self):
        manifest = '[()=>Promise.all([t.e("551113")]).then(t.bind(t,679e3)),"@site/docs/api-reference-and-guides/api-reference/zia/user-management/get-users.api.mdx",679e3]'
        routes = source.ROUTE.findall(manifest)
        self.assertEqual(1, len(routes))
        self.assertIn("get-users.api.mdx", routes[0][1])

    def test_decodes_embedded_json_without_executing_javascript(self):
        operation = {"description": "User's \\\"quoted\\\" path", "method": "get"}
        metadata = {"frontMatter": {"api": base64.b64encode(zlib.compress(json.dumps(operation).encode())).decode()}}
        encoded = json.dumps(metadata).replace("'", "\\'")
        chunk = "JSON.parse('" + encoded + "'); throw new Error('must never execute')"
        self.assertEqual(operation, source.operation_from(source.read_metadata(chunk)))

    def test_structured_contract_preserves_required_false_default_and_body_schema(self):
        metadata = {"source": "@site/docs/api-reference-and-guides/api-reference/zcc/controller/profile.api.mdx",
                    "id": "profile", "title": "Profile", "permalink": "/docs/profile"}
        operation = {"method": "put", "path": "/profiles/{id}", "servers": [{"url": "https://api.zsapi.net/zcc"}],
                     "parameters": [{"name": "id", "in": "path", "schema": {"type": "string"}},
                                    {"name": "enabled", "in": "query", "required": True, "schema": {"type": "boolean", "default": False}}],
                     "requestBody": {"required": True, "content": {"application/json": {"schema": {"type": "object", "required": ["name"], "properties": {"name": {"type": "string"}}}}}},
                     "responses": {"200": {}, "default": {}}}
        entry = source.endpoint_from_operation(metadata, operation)
        self.assertEqual("https://api.zsapi.net/zcc/profiles/{id}", entry["url"])
        self.assertTrue(entry["parameters"][0]["required"])
        self.assertEqual("false", entry["parameters"][1]["default"])
        self.assertEqual(["name"], entry["request_schema"]["required"])
        self.assertTrue(entry["request_body_required"])
        self.assertEqual(["200", "default"], entry["response_codes"])

    def test_pagination_requires_documented_start_and_preserves_zero_based_pages(self):
        parameters = [{"name": "page", "in": "query", "schema": {}}, {"name": "pageSize", "in": "query", "schema": {}}]
        self.assertIsNone(source.pagination_from({}, parameters))
        parameters[0]["schema"]["default"] = 0
        self.assertEqual(0, source.pagination_from({}, parameters)["start"])
        parameters[0]["schema"]["default"] = 1
        self.assertEqual(1, source.pagination_from({}, parameters)["start"])

    def test_failed_refresh_leaves_all_existing_catalogs_untouched(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            for name in ("zscaler_api_catalog.json", "zscaler_graphql_catalog.json", "zscaler_api_contracts.zip"):
                (output / name).write_bytes(b"existing reviewed catalog")
            with self.assertRaisesRegex(ValueError, "incomplete REST"):
                builder.write_catalogs([], output)
            self.assertTrue(all(path.read_bytes() == b"existing reviewed catalog" for path in output.iterdir()))

    def test_every_bundled_endpoint_matches_its_complete_official_contract(self):
        root = Path(__file__).resolve().parents[1]
        catalog = json.loads((root / "data/zscaler_api_catalog.json").read_text())
        with zipfile.ZipFile(root / "data/zscaler_api_contracts.zip") as archive:
            self.assertEqual(len(catalog), len(archive.namelist()))
            for entry in catalog:
                key = hashlib.sha256(entry["doc_url"].encode()).hexdigest()
                operation = json.loads(archive.read(key + ".json"))
                self.assertEqual(entry["method"], operation["method"].upper())
                self.assertEqual(entry["url"], operation["servers"][0]["url"].rstrip("/") + "/" + operation["path"].lstrip("/"))
                self.assertEqual(entry["response_codes"], list(operation["responses"]))
                self.assertEqual([p["name"] for p in entry["parameters"]], [p["name"] for p in operation.get("parameters", [])])

    def test_zcc_read_schema_exposes_forwarding_profile_under_on_net_policy(self):
        root = Path(__file__).resolve().parents[1]
        catalog = json.loads((root / "data/zscaler_api_catalog.json").read_text())
        entry = next(e for e in catalog if e["method"] == "GET" and e["url"].endswith("/zcc/papi/public/v1/application-profiles"))
        with zipfile.ZipFile(root / "data/zscaler_api_contracts.zip") as archive:
            key = hashlib.sha256(entry["doc_url"].encode()).hexdigest()
            operation = json.loads(archive.read(key + ".json"))
        policy = operation["responses"]["200"]["content"]["application/json"]["schema"]["properties"]["policies"]["items"]["properties"]
        profile = policy["onNetPolicy"]["properties"]
        self.assertTrue({"id", "name", "forwardingProfileActions", "forwardingProfileZpaActions"} <= profile.keys())


if __name__ == "__main__":
    unittest.main()
