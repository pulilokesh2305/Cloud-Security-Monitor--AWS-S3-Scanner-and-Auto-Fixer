# Cloud Security Monitor: AWS S3 Scanner and Auto-Fixer

## Problem
A public S3 bucket can expose private data to anyone on the internet. This tool scans every bucket,
finds risky settings, fixes them automatically and prints a report.

## What it checks
- Block Public Access missing or partly off
- Public ACL grants to AllUsers

## How it works
1. List all buckets
2. Check each bucket (is_risky)
3. Fix risky buckets (fix)
4. Print a JSON report (scan)

## Run the tests
```
pip install -r requirements.txt
pytest
```

## Live demo on a local fake AWS (Moto)
Terminal 1:
```
pip install "moto[server]"
moto_server -p 5000
```
Terminal 2 (Mac/Linux):
```
export AWS_ENDPOINT_URL=http://localhost:5000
export AWS_ACCESS_KEY_ID=test
export AWS_SECRET_ACCESS_KEY=test
python demo_setup.py
python monitor.py
```
On Windows PowerShell use `$env:AWS_ENDPOINT_URL="http://localhost:5000"` and so on.

## Screenshots
(Add before and after screenshots here)

## Architecture
(Add a diagram from draw.io here)

## Tested on
Moto, an AWS emulator, not on a real AWS account.

## Next steps
- Add checks for missing encryption and versioning
- Deploy on real AWS with CloudTrail, EventBridge, Lambda and a least-privilege IAM role
