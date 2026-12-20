# Cloud Security Monitor: AWS S3 Scanner and Auto-Fixer

A Python tool that scans AWS S3 buckets for risky public-access settings, fixes them automatically and reports what it found.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Tests](https://img.shields.io/badge/tests-pytest-green)
![CI](https://img.shields.io/badge/CI-GitHub%20Actions-lightgrey)

## Table of contents
- [Why this project](#why-this-project)
- [What it checks](#what-it-checks)
- [What it does when it finds a problem](#what-it-does-when-it-finds-a-problem)
- [Architecture](#architecture)
- [How it works](#how-it-works)
- [Project structure](#project-structure)
- [Tech stack](#tech-stack)
- [Setup](#setup)
- [Run the tests](#run-the-tests)
- [Live demo on a local fake AWS](#live-demo-on-a-local-fake-aws)
- [Screenshots](#screenshots)
- [Sample output](#sample-output)
- [Tested on](#tested-on)
- [Limitations](#limitations)
- [Next steps](#next-steps)
- [What I learned](#what-i-learned)

## Why this project
A public S3 bucket can expose private files to anyone on the internet, and many real data leaks started this way, usually from one misconfigured setting. This tool checks every bucket for the common mistakes and fixes them, so a misconfiguration does not stay open.

## What it checks

| Check | Risk |
|---|---|
| Block Public Access missing | The bucket has no protection against public access |
| Block Public Access partly off | One or more of the four safety switches is disabled |
| Public ACL grant | The ACL gives access to AllUsers (everyone on the internet) |

## What it does when it finds a problem
1. Turns on all four Block Public Access settings
2. Sets the bucket ACL to private
3. Records the bucket, the risks found and the action taken in a JSON report

## Architecture

### Overall flow

```mermaid
flowchart LR
    A[monitor.py] -->|boto3 API calls| B[(S3 service)]
    B -->|bucket list, settings, ACLs| A
    A --> C{Risky?}
    C -->|No| D[Skip bucket]
    C -->|Yes| E[Fix bucket]
    E -->|Block Public Access on + ACL private| B
    E --> F[JSON report]
```

### Where the AWS calls go

```mermaid
flowchart TB
    subgraph Local["Your laptop"]
        M[monitor.py + boto3]
        T[pytest tests]
        MS[Moto server<br/>fake AWS on port 5000]
    end
    subgraph Future["Planned: real AWS"]
        R[(Real S3)]
    end
    M -->|AWS_ENDPOINT_URL set| MS
    T -->|mock_aws in memory| MS
    M -.->|endpoint removed + real credentials| R
```

### Scan sequence

```mermaid
sequenceDiagram
    participant U as User
    participant M as monitor.py
    participant S as S3 (Moto)
    U->>M: python monitor.py
    M->>S: list_buckets()
    S-->>M: bucket names
    loop each bucket
        M->>S: get_public_access_block()
        M->>S: get_bucket_acl()
        S-->>M: settings and grants
        alt risky
            M->>S: put_public_access_block(all True)
            M->>S: put_bucket_acl(private)
        end
    end
    M-->>U: JSON report
```

## How it works
1. `list_buckets()` gets every bucket in the account
2. `is_risky()` checks each bucket's Block Public Access config and ACL
3. `fix()` secures any risky bucket
4. `scan()` collects the results and prints the report

## Project structure

```
cloud-security-monitor/
├── .github/
│   └── workflows/
│       └── test.yml          # runs pytest on every push
├── screenshots/              # demo screenshots used in this README
├── monitor.py                # scanner, fixer and report
├── test_monitor.py           # pytest tests
├── demo_setup.py             # creates a public demo bucket
├── requirements.txt          # boto3, moto[s3], pytest
├── .gitignore
└── README.md
```

## Tech stack
Python, boto3, Moto (AWS emulator), pytest, GitHub Actions, Git

## Setup

Requirements: Python 3.10 or newer, and Git.

```
git clone https://github.com/pulilokesh2305/cloud-security-monitor.git
cd cloud-security-monitor
python -m venv venv
```

Activate the virtual environment:

- Windows: `venv\Scripts\activate`
- Mac/Linux: `source venv/bin/activate`

Then install the packages:

```
pip install -r requirements.txt
```

## Run the tests

```
pytest
```

The test creates a deliberately public bucket, runs the scan, and checks that the bucket is flagged and clean afterwards.

## Live demo on a local fake AWS

**Terminal 1** starts the fake AWS server and stays running:

```
pip install "moto[server]"
moto_server -p 5000
```

**Terminal 2** (Windows PowerShell):

```
$env:AWS_ENDPOINT_URL="http://localhost:5000"
$env:AWS_ACCESS_KEY_ID="test"
$env:AWS_SECRET_ACCESS_KEY="test"
python demo_setup.py
python monitor.py
```

On Mac/Linux, set the variables with `export AWS_ENDPOINT_URL=http://localhost:5000`, `export AWS_ACCESS_KEY_ID=test` and `export AWS_SECRET_ACCESS_KEY=test`.

The credentials are fake. Moto does not check them, so any value works.

## Screenshots

**1. Before: a deliberately public bucket**

![before](screenshots/1-before.png)

**2. After the scan: bucket found and fixed**

![fixed](screenshots/2-fixed.png)

**3. Second run: nothing left to fix**

![clean](screenshots/3-clean.png)

## Sample output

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

A second run prints `[]`, which means every bucket is clean.

## Tested on
The Moto AWS emulator, not on a real AWS account.

## Limitations
- Moto does not enforce IAM permissions, so IAM behaviour is not tested here
- The scan runs when you start it, not automatically
- It currently checks Block Public Access and public ACLs only

## Next steps
- [ ] Add checks for missing bucket encryption and versioning
- [ ] Deploy on real AWS: CloudTrail and EventBridge to trigger the scan automatically, Lambda to run it, and a least-privilege IAM role
- [ ] Send alerts by email with SNS
- [ ] Add a severity level for each finding

## What I learned
- How S3 access control works: ACLs and Block Public Access
- How to test cloud code safely without a real account, using Moto
- How to automate a security fix and report it
- How to run tests automatically with GitHub Actions
