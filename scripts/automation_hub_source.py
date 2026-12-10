"""Read published Docusaurus contracts as data, without executing JavaScript.

The search index is not authoritative: some operation records contain site-wide
announcements instead of the API page. The site's route chunks embed the actual
OpenAPI operation as base64/zlib JSON in frontMatter.api.
"""

import base64
import json
import re
import time
import urllib.request
import urllib.parse
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ORIGIN = "https://automate.zscaler.com"
ROUTE = re.compile(r'\[\(\)=>((?:(?!"@site/).)*),"@site/(docs/[^"\n]+)",([\deE+.-]+)\]')
JS_STRING = re.compile(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'')


def decode_js_string(literal: str) -> str:
    # JSON.parse arguments use JS single-quoted strings. Decode the JS string
    # first; never eval a downloaded module (or treat a JS literal as Python).
    body = literal[1:-1]
    if literal[0] == "'":
        body = re.sub(r'\\.|"', lambda match: "'" if match[0] == "\\'" else '\\"' if match[0] == '"' else match[0], body)
    return json.loads('"' + body + '"')


def read_metadata(chunk: str) -> dict:
    match = re.search(r"JSON\.parse\((" + JS_STRING.pattern + r")\)", chunk)
    if not match:
        raise ValueError("Published documentation chunk has no metadata")
    return json.loads(decode_js_string(match.group(1)))


def fetch_text(url: str, cache_dir: Path | None = None) -> str:
    if not url.startswith(ORIGIN + "/"):
        raise ValueError("Documentation URL must use the Automation Hub origin")
    cache = cache_dir / Path(url).name if cache_dir else None
    if cache and cache.is_file():
        return cache.read_text(encoding="utf-8")
    for attempt in range(3):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "ZS-API-Client catalog builder"})
            with urllib.request.urlopen(request, timeout=60) as response:
                if urllib.parse.urlsplit(response.url).netloc != "automate.zscaler.com":
                    raise ValueError("Documentation redirected outside Automation Hub")
                text = response.read().decode("utf-8")
            if cache:
                cache.parent.mkdir(parents=True, exist_ok=True)
                cache.write_text(text, encoding="utf-8")
            return text
        except OSError:
            if attempt == 2:
                raise
            time.sleep(attempt + 1)


def published_documents(cache_dir: Path | None = None) -> list[tuple[dict, str]]:
    # Always refresh the entrypoint. Only content-hashed JS assets are cached.
    home = fetch_text(ORIGIN + "/")
    assets = re.findall(r'<script[^>]+src=["\']?(/assets/js/[^\s>"\']+)', home)
    main_url = next(path for path in assets if "/main." in path)
    runtime_url = next(path for path in assets if "/runtime~main." in path)
    main = fetch_text(ORIGIN + main_url, cache_dir)
    runtime = fetch_text(ORIGIN + runtime_url, cache_dir)
    maps = re.findall(r'\{((?:[\deE+.-]+:"[^"]+",?)+)\}', runtime)
    if len(maps) != 2:
        raise ValueError("Unrecognized documentation asset manifest")
    names, hashes = [{str(int(float(key))): value for key, value in re.findall(r'([\deE+.-]+):"([^"]+)"', mapping)} for mapping in maps]
    routes = []
    for loader, path, _ in ROUTE.findall(main):
        if not ("/api-reference/" in path and path.endswith(".api.mdx") or "/graphql-api-references/" in path):
            continue
        chunk_id = re.findall(r'\.e\("(\d+)"\)', loader)[-1]
        url = f"{ORIGIN}/assets/js/{names.get(chunk_id, chunk_id)}.{hashes[chunk_id]}.js"
        routes.append((path, url))
    published_paths = {
        path for path in re.findall(r'"@site/(docs/[^"\n]+)"', main)
        if "/api-reference/" in path and path.endswith(".api.mdx") or "/graphql-api-references/" in path
    }
    if {path for path, _ in routes} != published_paths:
        raise ValueError("Some published documentation routes could not be decoded")
    if len(routes) < 1000 or len({path for path, _ in routes}) != len(routes):
        raise ValueError("Incomplete or duplicate documentation route manifest")

    def load(route):
        path, url = route
        chunk = fetch_text(url, cache_dir)
        metadata = read_metadata(chunk)
        if metadata.get("source") != "@site/" + path:
            raise ValueError(f"Documentation asset does not match route: {path}")
        return metadata, chunk

    with ThreadPoolExecutor(max_workers=8) as pool:
        return list(pool.map(load, routes))


def operation_from(metadata: dict) -> dict | None:
    encoded = metadata.get("frontMatter", {}).get("api")
    if not encoded:
        return None
    return json.loads(zlib.decompress(base64.b64decode(encoded, validate=True)))


def schema_example(schema: dict, depth: int = 0):
    """Use explicit examples/defaults, otherwise produce an editable type template."""
    if not isinstance(schema, dict):
        # Some published recursive schemas contain a reference string in items.
        return None
    for key in ("example", "default"):
        if key in schema:
            return schema[key]
    if schema.get("enum"):
        return schema["enum"][0]
    if depth > 12 or "$ref" in schema:
        return None
    if schema.get("type") == "object" or "properties" in schema:
        return {key: schema_example(value, depth + 1) for key, value in schema.get("properties", {}).items()}
    if schema.get("type") == "array":
        return [schema_example(schema.get("items", {}), depth + 1)]
    return {"string": "string", "integer": 0, "number": 0, "boolean": False}.get(schema.get("type"))


def endpoint_from_operation(metadata: dict, operation: dict) -> dict:
    method = str(operation["method"]).upper()
    if method not in {"GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"}:
        raise ValueError(f"Unsupported published method: {method}")
    servers = operation.get("servers", [])
    if not servers:
        raise ValueError(f"No published API server for {metadata['id']}")
    base = servers[0]["url"].rstrip("/")
    if not base.startswith("https://"):
        raise ValueError(f"Non-HTTPS API server: {base}")
    source_path = metadata["source"].split("/api-reference/", 1)[1].split("/")
    endpoint = {
        "product": source_path[0],
        "category": " · ".join(operation.get("tags", [])) or source_path[1].replace("-", " ").title(),
        "name": metadata["title"], "method": method,
        "url": base + "/" + operation["path"].lstrip("/"),
        "description": operation.get("description", metadata.get("description", "")),
        "doc_url": ORIGIN + metadata["permalink"],
        "parameters": [], "response_codes": list(operation.get("responses", {})),
        "documentation_source": "published-openapi",
    }
    if "deprecated" in operation:
        endpoint["deprecated"] = operation["deprecated"]
    for parameter in operation.get("parameters", []):
        schema = parameter.get("schema", {})
        default = schema.get("default", "")
        endpoint["parameters"].append({
            "name": parameter["name"], "in": parameter["in"],
            "type": schema.get("format") or schema.get("type", ""),
            "required": parameter.get("required", False) or parameter["in"] == "path",
            "default": json.dumps(default) if not isinstance(default, str) else default,
            "description": parameter.get("description", ""),
            "schema": schema,
        })
    body = operation.get("requestBody", {})
    content = body.get("content", {})
    if content:
        content_type = "application/json" if "application/json" in content else next(iter(content))
        definition = content[content_type]
        endpoint["request_content_type"] = content_type
        endpoint["request_body_required"] = body.get("required", False)
        endpoint["request_schema"] = definition.get("schema", {})
        example = definition.get("example", schema_example(definition.get("schema", {})))
        raw = operation.get("postman", {}).get("body", {}).get("raw")
        if raw and content_type == "application/json":
            try:
                example = json.loads(raw)
            except json.JSONDecodeError:
                pass
        if example is not None:
            endpoint["request_body"] = example
    pagination = pagination_from(operation, endpoint["parameters"])
    if pagination:
        endpoint["pagination"] = pagination
    return endpoint


def pagination_from(operation: dict, parameters: list) -> dict | None:
    query = {p["name"].lower(): p for p in parameters if p["in"] == "query"}
    size = next((query[key]["name"] for key in ("pagesize", "page_size", "size", "limit") if key in query), None)
    for key, mode in (("page", "page"), ("offset", "offset")):
        if key in query and size:
            schema = query[key]["schema"]
            start = schema.get("default", schema.get("minimum"))
            # A field named page alone does not establish zero/one-based indexing.
            if isinstance(start, int) and not isinstance(start, bool) and start in (0, 1):
                return {"mode": mode, "position_param": query[key]["name"], "size_param": size, "start": start}
    cursor = next((query[key]["name"] for key in ("pageid", "cursor", "pagetoken", "page_token") if key in query), None)
    if cursor:
        def find_next(schema, prefix=""):
            if not isinstance(schema, dict):
                return None
            for name, child in schema.get("properties", {}).items():
                path = prefix + name
                if name in {"nextPage", "nextPageId", "nextCursor", "next_page", "next_cursor"}:
                    return path
                if found := find_next(child, path + "."):
                    return found
            return None
        for response in operation.get("responses", {}).values():
            for definition in response.get("content", {}).values():
                if next_field := find_next(definition.get("schema", {})):
                    result = {"mode": "cursor", "position_param": cursor, "next_field": next_field}
                    if size:
                        result["size_param"] = size
                    return result
    return None


def graphql_from_chunk(metadata: dict, chunk: str) -> dict | None:
    path = metadata["source"]
    if "/queries/" in path:
        kind = "query"
        domain = path.split("/domains/", 1)[1].split("/", 1)[0].replace("-", " ").title()
    elif "/types/" in path:
        kind, domain = "type", "Schema"
    else:
        return None
    # Preserve literal text nodes and code blocks; discard all executable JS.
    strings = [decode_js_string(match[1]) for match in re.finditer(r'children:(' + JS_STRING.pattern + r')', chunk)]
    templates = re.findall(r'children:`((?:\\.|[^`\\])*)`', chunk)
    templates = [text for text in templates if "${" not in text]
    query = next((text for text in templates + strings if re.match(r"\s*query\b", text)), "")
    return {
        "product": "zinsights", "kind": kind, "domain": domain,
        "name": metadata["title"], "description": metadata.get("description", ""),
        "details": "\n".join(strings + templates), "query": query.strip(),
        "endpoint": "https://api.zsapi.net/zins/graphql", "doc_url": ORIGIN + metadata["permalink"],
    }
