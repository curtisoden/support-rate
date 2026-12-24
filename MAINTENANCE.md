# Source and release maintenance

Repository objects use split licensing: authored software uses MIT (`LICENSE`);
authored papers and prose documentation use CC BY 4.0 (`LICENSE-PROSE`). Attribute
authored papers/documentation to Curtis M. Oden and preserve attribution for
third-party source, quoted, or cited material.

Edit this standalone repository. SOURCE_OWNER.json records the extraction
lineage; history preserves the prior provenance, dependency record and README.
The externally selected Git commit identifies each current build. Update the
package/version metadata and tests together; never rewrite historical journals.

The owned package workflow checks committed source bytes, pinned tools, offline
installation, source-archive rebuild parity and installed tests on Linux and
Windows with study namespaces absent. Numerical dependencies retain their
separate platform-specific hash locks. No R fit or model call is part of CI.

PRIVATE_WHEELS.json selects private dependencies by repository, tag, exact Git
commit, release/asset IDs, size and SHA-256. Download with ci/private_wheels.py;
use ST_SOURCE_READ_TOKEN only in the approved CI secret scope. Local maintenance
can pass --credential-file pointing at an owner-only file inside .creds.
Credentials never enter command arguments, artifact URLs, reports or Git files.

A reviewed release publishes a wheel, source archive and release-manifest.json
from a successful exact commit. Preserve the exact wheel bytes as the canonical
asset; archive metadata can make other build-context whole hashes differ.
Record local/Linux/Windows checks and compare source/archive wheel members.
Never move an existing version tag or overwrite a different asset. A new code
or metadata change receives a new reviewed version. Consumers update their own
trusted full-hash locks explicitly; tags alone do not select executable bytes.

RELEASE_WHEEL.json records the current reviewed canonical own wheel. CI reads
it using the same repository's Actions token, verifies full hash/metadata,
requires rebuilt member parity, and installs those exact release bytes.
A new version first removes the old own selection for candidate checks,
then records the new reviewed asset after release; old tags stay fixed.
