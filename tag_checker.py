"""Scan EC2 instances and S3 buckets for required tags and print a report."""

import argparse
import os
import sys

import boto3
from botocore.exceptions import ClientError

DEFAULT_ENDPOINT = "http://localhost:4566"
DEFAULT_REQUIRED_TAGS = ["Name", "Environment", "Owner"]


def make_client(service):
    return boto3.client(
        service,
        endpoint_url=os.environ.get("AWS_ENDPOINT_URL", DEFAULT_ENDPOINT),
        region_name=os.environ.get("AWS_DEFAULT_REGION", "us-east-1"),
        aws_access_key_id=os.environ.get("AWS_ACCESS_KEY_ID", "test"),
        aws_secret_access_key=os.environ.get("AWS_SECRET_ACCESS_KEY", "test"),
    )


def collect_ec2(ec2):
    resources = []
    paginator = ec2.get_paginator("describe_instances")
    for page in paginator.paginate():
        for reservation in page["Reservations"]:
            for instance in reservation["Instances"]:
                tags = {t["Key"]: t["Value"] for t in instance.get("Tags", [])}
                resources.append(
                    {"type": "ec2", "id": instance["InstanceId"], "tags": tags}
                )
    return resources


def collect_s3(s3):
    resources = []
    for bucket in s3.list_buckets()["Buckets"]:
        name = bucket["Name"]
        try:
            response = s3.get_bucket_tagging(Bucket=name)
            tags = {t["Key"]: t["Value"] for t in response["TagSet"]}
        except ClientError as error:
            if error.response["Error"]["Code"] == "NoSuchTagSet":
                tags = {}
            else:
                raise
        resources.append({"type": "s3", "id": name, "tags": tags})
    return resources


def check_compliance(resources, required_tags):
    """Return one finding per resource, with the list of missing tags."""
    findings = []
    for resource in resources:
        missing = [tag for tag in required_tags if tag not in resource["tags"]]
        findings.append(
            {
                "type": resource["type"],
                "id": resource["id"],
                "missing": missing,
                "compliant": not missing,
            }
        )
    return findings


def format_report(findings, required_tags):
    lines = [f"Required tags: {', '.join(required_tags)}", ""]
    for finding in findings:
        if finding["compliant"]:
            status = "OK"
        else:
            status = "MISSING " + ", ".join(finding["missing"])
        lines.append(f"[{finding['type']:<3}] {finding['id']:<30} {status}")
    total = len(findings)
    compliant = sum(1 for f in findings if f["compliant"])
    lines.append("")
    lines.append(f"Compliant: {compliant}/{total}")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description="AWS tag compliance checker")
    parser.add_argument(
        "--required",
        nargs="+",
        default=DEFAULT_REQUIRED_TAGS,
        help="Tag keys every resource must have",
    )
    args = parser.parse_args(argv)

    resources = collect_ec2(make_client("ec2")) + collect_s3(make_client("s3"))
    findings = check_compliance(resources, args.required)
    print(format_report(findings, args.required))
    return 0 if all(f["compliant"] for f in findings) else 1


if __name__ == "__main__":
    sys.exit(main())