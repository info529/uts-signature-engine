"""Public-safe provenance summaries for source manifests."""

from __future__ import annotations

from typing import Any

from uts_signature.sources.manifest import SourceManifest


def provenance_summary(manifest: SourceManifest) -> dict[str, Any]:
    """Return public-safe provenance fields for reports and scoring outputs."""
    return {
        "source_id": manifest.source_id,
        "source_name": manifest.source_name,
        "source_family": manifest.source_family,
        "public_url": manifest.public_url,
        "source_license_name": manifest.source_license_name,
        "source_license_url": manifest.source_license_url,
        "source_terms_url": manifest.source_terms_url,
        "license_or_terms_status": manifest.license_or_terms_status,
        "attribution_required": manifest.attribution_required,
        "attribution_text": manifest.attribution_text,
        "retrieval_method": manifest.retrieval_method,
        "retrieval_date": manifest.retrieval_date,
        "retrieval_tool": manifest.retrieval_tool,
        "retrieval_query_or_area": manifest.retrieval_query_or_area,
        "downloaded_by": manifest.downloaded_by,
        "geographic_scope": manifest.geographic_scope,
        "source_type": manifest.source_type,
        "public_repo_safe": manifest.public_repo_safe,
        "personal_data_risk": manifest.personal_data_risk,
        "include_in_public_repo": manifest.include_in_public_repo,
        "redistribution_notes": manifest.redistribution_notes,
        "derived_outputs_license_notes": manifest.derived_outputs_license_notes,
    }
