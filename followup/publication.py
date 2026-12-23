"""Post-study packaging fingerprints. Never rewrite the historical manifest."""

ORIGINAL_MANIFEST_SHA256 = "5289f9d26c1922fd69f851089bbf026ab944d49424b5752fabb15f662ed7e2a1"

# Only path redactions, documentation, checkout rules and the verifier changed
# among the original 32 inputs. See README.md in this directory.
PUBLIC_SHA256 = {
    ".gitattributes": "987084aeb99d15370d15753cf15aa3f0f5c52e85e1ae550865d80a8fbd44004d",
    ".gitignore": "220453584414eb3a3d417ce2b0c692555d5e54320a5db80ba46f7e2d94353d1b",
    "README.md": "1311c2eb9ac63a93d99ebca4153859775a208f6f52d296f55e04a410343acba3",
    "PROGRAM/SOURCES.md": "57f1f88f83d6f984ff0fc105c0540997c91a1d3c1e2f1f8fb920b47a7ebf6c78",
    "followup/freeze.py": "8a42f1e54e46340f50371bce1340891365667818fda2cb91c83210ee36faac6a",
}
