import boto3
from moto import mock_aws
from monitor import scan, is_risky


@mock_aws
def test_public_bucket_gets_fixed():
    s3 = boto3.client("s3", region_name="us-east-1")
    s3.create_bucket(Bucket="bad")
    s3.put_bucket_acl(Bucket="bad", ACL="public-read")
    alerts = scan(s3)
    assert alerts[0]["bucket"] == "bad"
    assert is_risky(s3, "bad") == []
