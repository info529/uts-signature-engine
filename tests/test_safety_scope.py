from uts_signature.safety import flag_disallowed_scope


def test_safety_checker_flags_obvious_disallowed_terms() -> None:
    findings = flag_disallowed_scope("request for exploit guidance and credential theft")

    assert "exploit guidance" in findings
    assert "credential theft" in findings
