# FMC / CDO NetworkGroup Resolver

This script resolves the members of a **Cisco Defense Orchestrator (CDO) / Cloud‑delivered FMC NetworkGroup**, including:

- ✅ Literal IPs / CIDRs
- ✅ Referenced Network, Host, Range, and FQDN objects
- ✅ Outputs normalized JSON (automation‑friendly)

It is designed to work well with:
- **n8n**
- **PowerShell**
- **Windows CMD**
- **Linux / macOS**
- **CI/CD pipelines**

---

## Requirements

- Python **3.9+**
- `requests` library
- Cisco CDO API token
- Network access to your CDO tenant

Install dependencies:

```bash
pip install requests


## Usage Examples Powershell

python script.py --domain-uuid <UUID> --base-url https://<BASE URL> --api-token <CDO_API> <group name>