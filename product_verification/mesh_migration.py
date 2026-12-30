"""Four historical publications fingerprint the verifier itself.

The reviewed changes only resolve local/archived mesh bytes. Keep the
original receipts intact. Require exact old and new hashes for this switch,
and exact current bytes for every other source, including the actual CAD.
"""

from pathlib import Path

from execution.identity import ROOT, digest


_REVIEWED = {
    "model/tpu_damping_box/gap_comparison_verification.py": (
        "b3efdfab6200f5061a6b3ae7188e98fa7ac362ad93eaf2d56303d0dd0d174f8a",
        "b394190f1732f38e17f8faba03560abfcfcf939d3269b0d69b4ef3e20b917389",
    ),
    "model/tpu_damping_box/uniform_l20_verification.py": (
        "15fa58762bb0cb31fbf2fc16a523b177fcd189692473b35b26788f1cc774064c",
        "2bc43536876ba9273dcbd69cf107d0f3fae0f3cb2d1e9fe141d623f350870052",
    ),
    "model/dental_travel_case_liner/rotary_l20_uniform_verification.py": (
        "bdf584ecaf9cd01b8e10acee93ff5f2a9ce37dc4786afccee2194058e606c43a",
        "ad080a1106b1ec7be46512cb128f66a58ab64d44596a6fd664b7f399136a5869",
    ),
    "model/dental_travel_case_liner/rotary_l20_verification.py": (
        "77c261d90b43835b8a1d1eb89b03493ec44fbc75e25b40f888a98c0ef635f218",
        "cfe184ab01facbe5e0ba281d24c911741f07b46e46fd2d9f7580f03a475fa30d",
    ),
}


def matches_source(path, recorded):
    actual = digest(path)
    if actual == recorded:
        return True
    path = Path(path).resolve()
    return path.is_relative_to(ROOT) and _REVIEWED.get(path.relative_to(ROOT).as_posix()) == (recorded, actual)
