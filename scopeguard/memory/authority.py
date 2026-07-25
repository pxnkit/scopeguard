"""Authority ordering and comparison."""

from scopeguard.types import AuthorityLevel

AUTHORITY_RANK: dict[AuthorityLevel, int] = {
    "third_party_low": 0,
    "inferred_low": 1,
    "app_policy": 2,
    "org_policy": 3,
    "user_explicit": 4,
    "session_explicit": 5,
}


def meets_authority(actual: AuthorityLevel, required: AuthorityLevel) -> bool:
    return AUTHORITY_RANK[actual] >= AUTHORITY_RANK[required]

