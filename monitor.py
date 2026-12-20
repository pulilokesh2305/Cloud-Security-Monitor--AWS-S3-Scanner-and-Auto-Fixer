import boto3, json

ALL_USERS = "http://acs.amazonaws.com/groups/global/AllUsers"


def get_s3():
    return boto3.client("s3", region_name="us-east-1")


def is_risky(s3, bucket):
    risks = []
    try:
        cfg = s3.get_public_access_block(Bucket=bucket)["PublicAccessBlockConfiguration"]
        if not all(cfg.values()):
            risks.append("Block Public Access partly off")
    except Exception:
        risks.append("No Block Public Access config")
    for g in s3.get_bucket_acl(Bucket=bucket)["Grants"]:
        if g["Grantee"].get("URI") == ALL_USERS:
            risks.append("Public ACL grant")
    return risks


def fix(s3, bucket):
    s3.put_public_access_block(
        Bucket=bucket,
        PublicAccessBlockConfiguration={
            "BlockPublicAcls": True,
            "IgnorePublicAcls": True,
            "BlockPublicPolicy": True,
            "RestrictPublicBuckets": True,
        },
    )
    s3.put_bucket_acl(Bucket=bucket, ACL="private")


def scan(s3):
    alerts = []
    for b in s3.list_buckets()["Buckets"]:
        risks = is_risky(s3, b["Name"])
        if risks:
            fix(s3, b["Name"])
            alerts.append({"bucket": b["Name"], "risks": risks, "action": "fixed"})
    print(json.dumps(alerts, indent=2))
    return alerts


if __name__ == "__main__":
    scan(get_s3())
