"""Create sample EC2 instances and S3 buckets in MiniStack for testing."""

from tag_checker import make_client

ec2 = make_client("ec2")
s3 = make_client("s3")


def tags(**kwargs):
    return [{"Key": k, "Value": v} for k, v in kwargs.items()]


def launch(name_tags):
    ec2.run_instances(
        ImageId="ami-12345678",
        MinCount=1,
        MaxCount=1,
        InstanceType="t2.micro",
        TagSpecifications=[{"ResourceType": "instance", "Tags": name_tags}],
    )


launch(tags(Name="web-1", Environment="dev", Owner="faiz"))
launch(tags(Name="worker-1"))

s3.create_bucket(Bucket="tagged-bucket")
s3.put_bucket_tagging(
    Bucket="tagged-bucket",
    Tagging={"TagSet": tags(Name="tagged", Environment="dev", Owner="faiz")},
)
s3.create_bucket(Bucket="untagged-bucket")

print("seeded")