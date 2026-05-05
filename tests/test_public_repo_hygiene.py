from uts_signature.public_repo import flag_public_repo_hygiene


def test_public_repo_checker_flags_secret_assignment() -> None:
    findings = flag_public_repo_hygiene("api_key = 'example_value_that_should_not_commit'")

    assert "secret_assignment" in findings


def test_public_repo_checker_flags_private_key_pattern() -> None:
    findings = flag_public_repo_hygiene("-----BEGIN PRIVATE KEY-----")

    assert "private_key" in findings
