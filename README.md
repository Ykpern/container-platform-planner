# Container Platform Planner

[![Tests](https://github.com/Ykpern/container-platform-planner/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/container-platform-planner/actions/workflows/tests.yml)

Deployment manifests describe what should run, while placement determines where replicas fit. This project illustrates both without requiring a running Kubernetes cluster.

## How it works

The manifest builder validates application identifiers, ports and replica counts and creates deployment-like records. The placement model sorts replica groups and assigns them to simulated nodes with two slots, preferring lower same-application occupancy among available nodes.

### Simulated replica placement

The placement algorithm attempts to distribute replicas across nodes that have free slots, preferring lower same-application occupancy within those nodes.

```mermaid
flowchart TD
    A["Application replica requirements"] --> B["Order applications by replica count"]
    B --> C["Select next replica"]
    C --> D["Find existing nodes with free capacity"]
    D --> E{"A node has a free slot?"}
    E -->|No| F["Create a simulated node"]
    E -->|Yes| G["Rank eligible nodes by same-app count and load"]
    F --> H["Place replica"]
    G --> H
    H --> I{"Replicas remain?"}
    I -->|Yes| C
    I -->|No| J["Calculate remaining slots per node"]
    J --> K["Placement and total replica report"]
```

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/container-platform-planner.git
cd container-platform-planner
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`applications` includes name, image, port and replica count. Images are text values; they are not pulled or executed.

| Field | Shape in the fixture |
| --- | --- |
| `applications` | array (2 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "applications": [
    {
      "name": "api",
      "image": "example/api",
      "port": 8080,
      "replicas": 3
    },
    {
      "name": "worker",
      "image": "example/worker",
      "port": 9090,
      "replicas": 2
    }
  ]
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `total_replicas` | Configured replica total | `5` |
| `engineering_analysis.node_count` | Simulated nodes required | `3` |
| `engineering_analysis.nodes` | Pod placements and free slots | 3 items; first: `{"id": 0, "pods": [{"app": "api", "replica": 0}, {"app": "api", "replica": 1}], "free_slots": 0}` |

The `engineering_analysis` section comes from `bin_packing.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Change the replica count of one service and observe how generated manifests and simulated node capacity change.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`manifest_builder.py`](manifest_builder.py) | Generate deployment manifests. |
| [`deployment_report.py`](deployment_report.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`bin_packing.py`](bin_packing.py) | Simulate replica placement. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `bin_packing.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_bin_packing.py`](test_bin_packing.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['total_replicas'], 5)
self.assertEqual(report['node_count'], 3)
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_manifest_builder.py
python test_deployment_report.py
python test_server.py
python test_bin_packing.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

No cluster is contacted; real CPU/memory requests, scheduling constraints, network policies and rollout behavior are not implemented.
