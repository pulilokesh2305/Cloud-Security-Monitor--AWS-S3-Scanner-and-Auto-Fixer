# STRIDE Threat Model: AWS S3 Scanner and Auto-Fixer

## Scope
`monitor.py` lists S3 buckets, checks Block Public Access and the ACL for AllUsers grants, fixes risky buckets and prints a JSON report. It has been tested with Moto, not a real AWS account.

**Assets:** AWS credentials, bucket data and settings, the scanner code, the report.

**Data flow:** user or CI → monitor.py → S3 API → monitor.py → JSON on screen

**Trust boundaries:** the machine running the script ↔ AWS; the GitHub repository ↔ the CI runner.

## Threats

| STRIDE | Threat | Current state | Planned mitigation | Priority |
|---|---|---|---|---|
| Spoofing | Stolen AWS keys let an attacker act as the scanner | Uses boto3's default credentials; no role defined | Use a short-lived IAM role; never commit keys | High |
| Spoofing | A changed endpoint setting sends requests to a fake S3, giving a false "safe" result | Endpoint is not checked | Show the account and endpoint before scanning | Medium |
| Tampering | Someone alters the code so it weakens bucket settings | CI workflow in the repo | Protect the main branch and review changes | Medium |
| Repudiation | No proof of who changed a bucket, or when | Report has no time or identity and is not saved | Add timestamp and caller ID, save the report, enable CloudTrail | Medium |
| Information disclosure | The report reveals which buckets were exposed | Printed to the console | Keep it out of public logs; restrict access | Medium |
| Information disclosure | Public access goes undetected | Bucket policies and AuthenticatedUsers grants are not checked | Add both checks | High |
| Denial of service | Auto-fix breaks a bucket that is meant to be public, such as a website | Fixes immediately | Add dry-run by default and an allow list | High |
| Denial of service | One failed API call stops the whole scan | Errors in ACL reads and fixes are not handled | Handle errors per bucket and report failures | Medium |
| Elevation of privilege | The scanner's identity has more rights than it needs | No IAM policy defined | Allow only list buckets, and get and put for Block Public Access and ACLs | High |

## Other limitation
Any error while reading Block Public Access is reported as "No Block Public Access config", including permission errors. Catch the specific "not found" error instead.
