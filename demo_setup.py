"""Creates a deliberately public bucket on the local Moto server for your demo screenshots.
Run the Moto server first, and set the env vars from the README."""
import boto3

s3 = boto3.client("s3", region_name="us-east-1")
s3.create_bucket(Bucket="demo-public-bucket")
s3.put_bucket_acl(Bucket="demo-public-bucket", ACL="public-read")
print("Created demo-public-bucket (public)")
