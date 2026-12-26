# Container Platform Planner

Deployment manifests describe what should run, while placement determines where replicas fit. This project illustrates both without requiring a running Kubernetes cluster.

[![Tests](https://github.com/Ykpern/container-platform-planner/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/container-platform-planner/actions/workflows/tests.yml)

## A manifest is not a deployment

The manifest builder validates application identifiers, ports and replica counts and creates deployment-like records. The placement model sorts replica groups and assigns them to simulated nodes with two slots, preferring lower same-application occupancy among available nodes.

Generating desired-state records and deciding a simulated placement are different tasks. Capacity and same-application occupancy guide placement, but the planner never contacts a cluster or schedules real containers.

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

### Source paths

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`manifest_builder.py`](manifest_builder.py) | Generate deployment manifests | `manifest` |
| [`deployment_report.py`](deployment_report.py) | Manifest and capacity report (scenario orchestration) | `base_run`, `run` |
| [`bin_packing.py`](bin_packing.py) | Simulate replica placement | `place`, `analyze` |

## Place five replicas into synthetic slots

The sample asks for three API and two worker replicas. The manifest reports five desired replicas, and the placement model uses three simulated two-slot nodes.

`applications` includes name, image, port and replica count. Images are text values; they are not pulled or executed.

Input from [`examples/scenario.json`](examples/scenario.json):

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

| Measurement | Result | Report field |
| --- | --- | --- |
| Configured replica total | `5` | `total_replicas` |
| Simulated nodes required | `3` | `engineering_analysis.node_count` |
| Pod placements and free slots | 3 items; first: `{"id": 0, "pods": [{"app": "api", "replica": 0}, {"app": "api", "replica": 1}], "free_slots": 0}` | `engineering_analysis.nodes` |

## Reproduce the simulation

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/container-platform-planner.git
cd container-platform-planner
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Explore a different input

Change the replica count of one service and observe how generated manifests and simulated node capacity change.

## Model assumptions and limits

No cluster is contacted; real CPU/memory requests, scheduling constraints, network policies and rollout behavior are not implemented.

## Algorithm verification

[`test_bin_packing.py`](test_bin_packing.py) checks the sample invariants, including:

```python
self.assertEqual(report['total_replicas'], 5)
self.assertEqual(report['node_count'], 3)
```

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_manifest_builder.py
python test_deployment_report.py
python test_server.py
python test_bin_packing.py
python test_client.py
python test_batch_runner.py
```

<details>
<summary>Interactive replay — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>
