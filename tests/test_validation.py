import os
import unittest
import yaml

class TestVictoriaMetricsClusterConfig(unittest.TestCase):
    def test_core_files_exist(self):
        required_files = [
            "README.md",
            "Makefile",
            "SECURITY.md",
            ".gitattributes",
            ".github/workflows/ci.yml",
            "scripts/healthcheck.sh",
            "config/production.env.example",
            "docker-compose.yml",
            "vmagent-config.yml",
            "helm/victoria-metrics-cluster/Chart.yaml",
            "helm/victoria-metrics-cluster/values.yaml",
            "helm/victoria-metrics-cluster/templates/vmstorage-statefulset.yaml",
            "helm/victoria-metrics-cluster/templates/vminsert-deployment.yaml",
            "helm/victoria-metrics-cluster/templates/vmselect-deployment.yaml",
            "helm/victoria-metrics-cluster/templates/vmagent-configmap.yaml",
            "helm/victoria-metrics-cluster/templates/vmagent-deployment.yaml",
            "helm/victoria-metrics-cluster/templates/services.yaml",
            "docs/architecture.svg"
        ]
        for file_path in required_files:
            self.assertTrue(os.path.exists(file_path), f"Missing required file: {file_path}")

    def test_docker_compose_cluster_topology(self):
        with open("docker-compose.yml", "r", encoding="utf-8") as f:
            compose = yaml.safe_load(f)
        
        self.assertIn("services", compose)
        services = compose["services"]
        self.assertIn("vmstorage-1", services)
        self.assertIn("vmstorage-2", services)
        self.assertIn("vminsert", services)
        self.assertIn("vmselect", services)
        self.assertIn("vmagent", services)

    def test_vmagent_config_remote_write(self):
        with open("vmagent-config.yml", "r", encoding="utf-8") as f:
            agent_cfg = yaml.safe_load(f)
        
        self.assertIn("remote_write", agent_cfg)
        self.assertTrue(any("vminsert" in rw["url"] for rw in agent_cfg["remote_write"]))

    def test_helm_chart_metadata(self):
        with open("helm/victoria-metrics-cluster/Chart.yaml", "r", encoding="utf-8") as f:
            chart = yaml.safe_load(f)
        self.assertEqual(chart.get("name"), "victoria-metrics-cluster")
        self.assertEqual(chart.get("apiVersion"), "v2")

        with open("helm/victoria-metrics-cluster/values.yaml", "r", encoding="utf-8") as f:
            values = yaml.safe_load(f)
        self.assertIn("vmstorage", values)
        self.assertIn("vminsert", values)
        self.assertIn("vmselect", values)
        self.assertIn("vmagent", values)

        with open("helm/victoria-metrics-cluster/templates/vmselect-deployment.yaml", "r", encoding="utf-8") as f:
            vmselect_tpl = f.read()
        self.assertIn("app.kubernetes.io/name: vmselect", vmselect_tpl)
        self.assertIn("containerPort: 8481", vmselect_tpl)

        with open("helm/victoria-metrics-cluster/templates/vminsert-deployment.yaml", "r", encoding="utf-8") as f:
            vminsert_tpl = f.read()
        self.assertNotIn("containerPort: 8481", vminsert_tpl)

        with open("helm/victoria-metrics-cluster/templates/services.yaml", "r", encoding="utf-8") as f:
            svc_tpl = f.read()
        for comp in ["vmstorage", "vminsert", "vmselect", "vmagent"]:
            self.assertIn(f"app.kubernetes.io/name: {comp}", svc_tpl)

    def test_architecture_diagram_white_theme(self):
        with open("docs/architecture.svg", "r", encoding="utf-8") as f:
            svg = f.read()
        self.assertIn('fill="#ffffff"', svg, "Must have pure white background")
        self.assertIn("VictoriaMetrics", svg)

if __name__ == "__main__":
    unittest.main()
