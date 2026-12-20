import boto3

s3 = boto3.client("s3", region_name="us-east-1")

# Bucket 2: private, but has no Block Public Access config at all
s3.create_bucket(Bucket="demo-no-block-bucket")

# Bucket 3: Block Public Access only partly on
s3.create_bucket(Bucket="demo-partial-block-bucket")
s3.put_public_access_block(
    Bucket="demo-partial-block-bucket",
    PublicAccessBlockConfiguration={
        "BlockPublicAcls": True,
        "IgnorePublicAcls": False,
        "BlockPublicPolicy": True,
        "RestrictPublicBuckets": False,
    },
)
print("Created demo-no-block-bucket and demo-partial-block-bucket")