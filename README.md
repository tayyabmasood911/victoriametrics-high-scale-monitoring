# VictoriaMetrics High-Scale Distributed Monitoring Architecture

<div align="center">

[![Status](https://img.shields.io/badge/status-production--ready-brightgreen?style=for-the-badge&logo=victoriametrics)]()
[![Domain](https://img.shields.io/badge/domain-Observability%20%26%20TSDB-blueviolet?style=for-the-badge)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](LICENSE)
[![Security Policy](https://img.shields.io/badge/security-hardened-red?style=for-the-badge&logo=shield)](SECURITY.md)

</div>

---

## 📌 Executive Summary

**VictoriaMetrics High-Scale Monitoring** delivers an enterprise distributed time-series database (TSDB) architecture designed to ingest, compress, and query millions of metrics per second with sub-second latency and minimal hardware resource footprints.

Unlike single-node TSDB installations, this repository provides complete cloud-native clustering implementations for both Docker Compose and Kubernetes Helm:
- **`vmstorage`**: Distributed, stateful TSDB partition nodes handling ZSTD-compressed time-series blocks, multi-month retention, and inverted index lookups.
- **`vminsert`**: Stateless, high-throughput ingestion proxies routing data points via consistent hashing with 2x replication across storage nodes.
- **`vmselect`**: Stateless query engines executing standard PromQL and advanced MetricsQL queries with multi-level result caching.
- **`vmagent`**: Lightweight metric collection daemon with Prometheus scraping compatibility, stream aggregation, and persistent disk buffering.

### Key Operational Outcomes
- **Horizontal Elasticity:** Ingestion (`vminsert`) and query (`vmselect`) capacity scale independently via Kubernetes HPA without storage resharding downtime.
- **Superior Storage Efficiency:** ZSTD block compression achieves up to 10x storage savings compared to standard Prometheus TSDB instances.
- **High Availability & Zero Data Loss:** Multi-replica consistent hashing (`replicationFactor: 2`) ensures zero downtime during availability-zone or pod outages.
- **Multi-Tenant Isolation:** Native support for segregated tenant routing (`/insert/<accountID>/prometheus` and `/select/<accountID>/prometheus`).

---

## 🏗️ System Architecture

The following pure-white architectural vector diagram details the distributed telemetry flow from agent scrapers through consistent hashing ingestion to partitioned storage and cached query engines:

<div align="center">
  <img src="docs/architecture.svg" alt="VictoriaMetrics Distributed Cluster Architecture" width="100%" />
</div>

---

## ✨ Component Breakdown & Responsibilities

| Component | Nature | Scale Characteristics | Primary Duty |
| :--- | :--- | :--- | :--- |
| **`vmagent`** | Edge Daemon | Minimal RAM (~50MB) | Scrapes targets, buffers writes to disk during network blips, and pushes to `vminsert`. |
| **`vminsert`** | Stateless Proxy | Horizontal HPA | Hashes time-series labels, shards writes evenly, and enforces replication factors. |
| **`vmstorage`**| Stateful Storage | Partitioned Disks | Manages raw TSDB blocks, merges indices, and enforces data retention policies. |
| **`vmselect`** | Stateless Query | Memory Cache (2Gi+) | Evaluates PromQL/MetricsQL queries across all storage nodes with scatter-gather parallelization. |
| **`grafana`**  | Visualization | Connected to `vmselect` | Serves real-time SRE dashboards and gold signals visualization. |

---

## 📂 Repository Layout

```text
.
├── docker-compose.yml                   # Complete distributed cluster (vmstorage x2, vminsert, vmselect, vmagent, Grafana)
├── vmagent-config.yml                   # Production scraping & remote-write buffer configuration
├── Makefile                             # Unified build, test, and lint targets
├── SECURITY.md                          # Responsible vulnerability disclosure policy
├── .gitattributes                       # Cross-platform line-ending & GitHub Linguist overrides
├── helm/
│   └── victoria-metrics-cluster/        # Enterprise production Kubernetes Helm chart
│       ├── Chart.yaml                   # Helm v2 metadata
│       ├── values.yaml                  # Resource requests, limits, replicas, and storage configs
│       └── templates/
│           ├── vmstorage-statefulset.yaml # StatefulSet with PersistentVolumeClaim templates
│           ├── vminsert-deployment.yaml   # Stateless ingestion Deployment
│           ├── vmselect-deployment.yaml   # Stateless query Deployment
│           ├── vmagent-configmap.yaml     # Scrape configuration ConfigMap for vmagent
│           ├── vmagent-deployment.yaml    # Stateless scraping agent Deployment
│           └── services.yaml              # Headless & ClusterIP Service definitions
├── config/
│   └── production.env.example           # Environment template for container parameters
├── docs/
│   └── architecture.svg                 # Pure white theme architectural vector diagram
├── scripts/
│   └── healthcheck.sh                   # Cluster component health diagnostic probe
└── tests/
    └── test_validation.py               # Automated configuration & Helm manifest verification suite
```

---

## ⚡ Quick Start & Verification

### Prerequisites
- Docker Engine `>= 24.0` & Docker Compose v2
- Python `>= 3.9` with `pyyaml`
- Kubernetes `>= 1.26` & Helm v3 (for Helm deployments)

### 1. Validate Configurations
Execute automated verification tests across all YAML files, compose topology, and Helm templates:
```bash
python3 -m unittest discover -s tests -p "test_*.py"
```

### 2. Launch Local Multi-Node Cluster
Spin up the complete 6-container VictoriaMetrics cluster:
```bash
docker compose up -d
```

### 3. Verify Cluster Health
Run the automated diagnostic probe:
```bash
bash scripts/healthcheck.sh
```

### 4. Query Metrics via MetricsQL
Test Prometheus API compatibility against the stateless query proxy:
```bash
# Query active time-series count
curl -G "http://localhost:8481/select/0/prometheus/api/v1/query" \
  --data-urlencode 'query=count({__name__=~".+"})'
```

### 5. Access Grafana Dashboard
Navigate to `http://localhost:3000` (Credentials: `admin` / `admin`). Configure datasource URL: `http://vmselect:8481/select/0/prometheus/`.

---

## ☸️ Kubernetes Helm Deployment

Deploy the high-availability cluster into an EKS/GKE cluster:

```bash
# Install or upgrade Helm release
helm upgrade --install vm-cluster ./helm/victoria-metrics-cluster \
  --namespace monitoring \
  --create-namespace \
  --values ./helm/victoria-metrics-cluster/values.yaml

# Verify statefulset and deployment readiness
kubectl get statefulsets,deployments,pods -n monitoring -l "app.kubernetes.io/instance=vm-cluster"
```

---

## 🛡️ Security & Hardening Controls

- **Internal Port Isolation:** `vmstorage` communication ports (`8400` and `8401`) are exposed strictly to internal Kubernetes ClusterIP networks; external ingress is blocked.
- **Tenant Isolation:** Enforces multi-tenant namespace partitioning to prevent cross-account telemetry leakage.
- **Non-Root Execution:** All containers execute as unprivileged system users (`nobody:nobody`, UID 65534).

---

## 📜 License

Distributed under the MIT License. See [LICENSE](LICENSE) for details.
