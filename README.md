# ☁️ Cloud Security Monitor: AWS S3 Scanner and Auto-Fixer

A Python-based security tool that scans AWS S3 buckets for risky public-access configurations, automatically remediates identified issues, and generates structured JSON security reports.

## 📑 Table of Contents

- [Why This Project](#why-this-project)
- [What It Checks](#what-it-checks)
- [Automated Remediation](#automated-remediation)
- [Architecture](#architecture)
- [How It Works](#how-it-works)
- [Project Structure](#project-structure)
- [Tech Stack](#tech-stack)
- [Setup](#setup)
- [Run the Tests](#run-the-tests)
- [Live Demo Using Local Fake AWS](#live-demo-using-local-fake-aws)
- [Sample Output](#sample-output)
- [Testing Environment](#testing-environment)
- [Threat Model](#threat-model)
- [Limitations](#limitations)
- [Future Improvements](#future-improvements)
- [What I Learned](#what-i-learned)

---

## 🔍 Why This Project

Misconfigured AWS S3 buckets can expose sensitive files and data to unauthorized users.

This project addresses common S3 security misconfigurations by developing an automated security monitoring tool that identifies public-access risks, applies remediation actions, and generates reports describing the issues found and the actions taken.

The tool uses Python and boto3 to interact with S3 and Moto to safely simulate AWS environments during testing.

## 🔐 What It Checks

| Security Check                            | Risk Identified                                                  |
| ----------------------------------------- | ---------------------------------------------------------------- |
| Missing Block Public Access configuration | Bucket lacks the complete public-access protection configuration |
| Partially disabled Block Public Access    | One or more of the four protection settings are disabled         |
| Public ACL grants                         | Bucket ACL grants access to AllUsers (public access)             |

## 🛠️ Automated Remediation

When a security issue is detected, the tool:

1. Enables all four S3 Block Public Access settings.
2. Sets the bucket ACL to private.
3. Records the affected bucket, identified risks, and remediation actions in a structured JSON report.

## 🏗️ Architecture

### 1. Overall System Architecture

```mermaid
flowchart TD
    A["monitor.py"] -->|"boto3 API calls"| B[("AWS S3")]
    B -->|"Bucket list, settings and ACLs"| A
    A --> C{"Security Risk Found?"}
    C -->|"No"| D["Skip Remediation"]
    C -->|"Yes"| E["Automated Fix"]
    E -->|"Enable Block Public Access"| B
    E -->|"Set ACL to Private"| B
    E --> F["Generate JSON Report"]
    D --> F
```

### 2. Execution Environment

```mermaid
flowchart TB
    subgraph Local["Local Development Environment"]
        M["monitor.py + boto3"]
        T["pytest Test Suite"]
        MS["Moto Server - Fake AWS"]
    end

    subgraph AWS["Planned Real AWS Deployment"]
        R[("Amazon S3")]
    end

    M -->|"AWS_ENDPOINT_URL configured"| MS
    T -->|"Moto mock_aws"| MS
    M -.->|"Future integration with real credentials"| R
```

### 3. S3 Security Scanning Sequence

```mermaid
sequenceDiagram
    participant U as User
    participant M as monitor.py
    participant S as S3 (Moto)

    U->>M: Run python monitor.py
    M->>S: list_buckets()
    S-->>M: Return bucket names

    loop For each bucket
        M->>S: get_public_access_block()
        M->>S: get_bucket_acl()
        S-->>M: Return settings and ACLs

        alt Security risk detected
            M->>S: put_public_access_block(all True)
            M->>S: put_bucket_acl(private)
        else No security risk
            M->>M: Skip remediation
        end
    end

    M-->>U: Generate JSON security report
```

## ⚙️ How It Works

The application follows a simple scanning and remediation workflow:

1. **Bucket Discovery:** `list_buckets()` retrieves the buckets available in the account.
2. **Security Assessment:** `is_risky()` checks the Block Public Access configuration and bucket ACL permissions.
3. **Automated Remediation:** `fix()` applies security configurations to buckets identified as risky.
4. **Reporting:** `scan()` collects the results and generates a structured JSON report.

## 📂 Project Structure

```text
cloud-security-monitor/
│
├── .github/
│   └── workflows/
│       └── test.yml          # GitHub Actions CI workflow
│
├── monitor.py                # Security scanner and remediation logic
├── test_monitor.py            # Automated pytest tests
├── demo_setup.py              # Creates a public demo bucket
├── demo_setup2.py             # Creates Block Public Access demo buckets
├── THREAT_MODEL.md            # STRIDE threat model
├── requirements.txt           # Project dependencies
├── .gitignore
└── README.md
```

## 🧰 Tech Stack

| Category             | Technologies   |
| -------------------- | -------------- |
| Programming Language | Python 3.10+   |
| AWS SDK              | boto3          |
| Cloud Service        | Amazon S3      |
| AWS Simulation       | Moto           |
| Testing              | pytest         |
| CI/CD                | GitHub Actions |
| Version Control      | Git, GitHub    |

## 🚀 Setup

### Prerequisites

- Python 3.10 or newer
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/pulilokesh2305/Cloud-Security-Monitor--AWS-S3-Scanner-and-Auto-Fixer.git
cd Cloud-Security-Monitor--AWS-S3-Scanner-and-Auto-Fixer
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it:

**Windows:**

```bash
venv\Scripts\activate
```

**Mac/Linux:**

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

## 🧪 Run the Tests

Execute the automated test suite using:

```bash
pytest
```

The test creates a bucket with a public ACL, runs the scanner, and verifies that the risk is fixed.

Moto is used to simulate AWS services without requiring a real AWS account.

## 🖥️ Live Demo Using Local Fake AWS

The project can also be demonstrated using a local Moto server.

### Terminal 1: Start the Moto Server

Install the Moto server package:

```bash
pip install "moto[server]"
```

Start the local server:

```bash
moto_server -p 5000
```

Keep this terminal running.

### Terminal 2: Configure the Environment

**Windows PowerShell:**

```powershell
$env:AWS_ENDPOINT_URL="http://localhost:5000"
$env:AWS_ACCESS_KEY_ID="test"
$env:AWS_SECRET_ACCESS_KEY="test"
```

**Mac/Linux:**

```bash
export AWS_ENDPOINT_URL=http://localhost:5000
export AWS_ACCESS_KEY_ID=test
export AWS_SECRET_ACCESS_KEY=test
```

### Create and Scan a Demo Bucket

Create an intentionally misconfigured bucket:

```bash
python demo_setup.py
```

Run the security scanner:

```bash
python monitor.py
```

The scanner identifies the public-access risks, applies the configured remediation actions, and generates a JSON report.

**Note:** The credentials used here are dummy credentials. Moto provides a simulated AWS environment and does not authenticate against a real AWS account.

## 📊 Sample Output

Example JSON report:

```json
[
  {
    "bucket": "demo-public-bucket",
    "risks": [
      "No Block Public Access config",
      "Public ACL grant"
    ],
    "action": "fixed"
  }
]
```

After remediation, running the scanner again should return:

```json
[]
```

This indicates that no additional issues were identified by the implemented checks.

## 🧪 Testing Environment

The project has been tested using the **Moto AWS emulator**, rather than a live AWS account.

The automated test covers detection and remediation of a public-ACL bucket. `demo_setup2.py` creates buckets with missing and partial Block Public Access settings for manual checks.

## Threat Model

See the [STRIDE threat model](THREAT_MODEL.md) for the scanner's security risks and planned mitigations.

## ⚠️ Limitations

- Moto does not fully enforce AWS IAM permissions, so real IAM permission behaviour is not validated.
- The scanner executes when manually started and does not currently run continuously.
- Security checks currently focus on Block Public Access configurations and public ACL grants.
- The implementation has been tested against the Moto emulator, not a production AWS environment.

## 🔮 Future Improvements

- [ ] Add checks for missing S3 bucket encryption.
- [ ] Add checks for S3 bucket versioning.
- [ ] Integrate AWS CloudTrail and EventBridge for event-driven monitoring.
- [ ] Deploy the scanning logic using AWS Lambda and a least-privilege IAM role.
- [ ] Add SNS-based email notifications for detected security risks.
- [ ] Introduce severity levels for security findings.

## 📚 What I Learned

- Understanding AWS S3 access control, ACLs, and Block Public Access configurations.
- Using boto3 to interact with AWS services programmatically.
- Building automated cloud security scanning and remediation workflows.
- Testing AWS-related Python applications safely using Moto.
- Writing automated tests with pytest.
- Integrating GitHub Actions for continuous integration.

---

**Developed by Puli Lokesh**

*AWS Cloud Security | Python | boto3 | Automated Security Remediation*
