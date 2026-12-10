from tag_checker import check_compliance, format_report

REQUIRED = ["Name", "Environment", "Owner"]


def test_fully_tagged_resource_is_compliant():
    resources = [
        {
            "type": "ec2",
            "id": "i-1",
            "tags": {"Name": "web", "Environment": "dev", "Owner": "faiz"},
        }
    ]
    findings = check_compliance(resources, REQUIRED)
    assert findings[0]["compliant"] is True
    assert findings[0]["missing"] == []


def test_missing_tags_are_listed():
    resources = [{"type": "s3", "id": "logs", "tags": {"Name": "logs"}}]
    findings = check_compliance(resources, REQUIRED)
    assert findings[0]["compliant"] is False
    assert findings[0]["missing"] == ["Environment", "Owner"]


def test_resource_with_no_tags_misses_everything():
    resources = [{"type": "ec2", "id": "i-2", "tags": {}}]
    findings = check_compliance(resources, REQUIRED)
    assert findings[0]["missing"] == REQUIRED


def test_report_shows_summary_count():
    resources = [
        {
            "type": "ec2",
            "id": "i-1",
            "tags": {"Name": "a", "Environment": "dev", "Owner": "x"},
        },
        {"type": "s3", "id": "b", "tags": {}},
    ]
    findings = check_compliance(resources, REQUIRED)
    report = format_report(findings, REQUIRED)
    assert "Compliant: 1/2" in report
    assert "MISSING Name, Environment, Owner" in report