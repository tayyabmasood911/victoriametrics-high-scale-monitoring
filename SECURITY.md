# Security Policy

## Supported Versions

The following versions of this project are currently supported with security updates:

| Version | Supported          |
| ------- | ------------------ |
| 1.x.x   | :white_check_mark: |
| < 1.0.0 | :x:                |

## Reporting a Vulnerability

We take the security and data integrity of our high-scale telemetry storage platform seriously. If you discover a vulnerability or potential security flaw, please report it responsibly.

### Disclosure Process

1. **Private Reporting**: Please **DO NOT** file a public GitHub issue. Send your vulnerability report directly via email to **[tayyabmasood911@gmail.com](mailto:tayyabmasood911@gmail.com)** with the subject line `[SECURITY] victoriametrics-high-scale-monitoring Vulnerability`.
2. **Details to Include**:
   - Description of the vulnerability and attack vector.
   - Minimal reproduction script or configuration snippet.
   - Affected cluster component (`vmstorage`, `vminsert`, `vmselect`, `vmagent`).
   - Proposed mitigation or remediation patch if available.
3. **Response Timelines**:
   - **Initial Acknowledgement**: Within 24 hours.
   - **Triage & Assessment**: Within 72 hours.
   - **Remediation & Advisory Release**: Coordinated fix within 14 business days.

## Security Controls & Best Practices

- **Network Segregation**: The internal `vmstorage` replication ports (`8400` for insertion, `8401` for selection) must never be exposed outside the internal VPC or Kubernetes private network.
- **Tenant Isolation**: Multi-tenancy must be enforced at the `vminsert` and `vmselect` ingress gateways using tenant account IDs (`/insert/<accountID>/prometheus`).
- **Storage Encryption**: Underlying persistent volumes (EBS, persistent disks) require AES-256 KMS encryption at rest.

## Safe Harbor

We consider security research conducted in good faith under this policy to be authorized. We will not pursue legal action against researchers who adhere to responsible disclosure principles.
