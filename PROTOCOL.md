# SDPAP Independent Archive Protocol

SDPAP is an open protocol for recording the integrity and publication time of an
evidence archive. It does not establish that a document is true, authentic, or
legally admissible.

## Roles

### Author

The author collects artifacts, builds the manifest, and publishes the artifact
set and its public manifest.

The author must not publish or distribute private, restricted, or personal data
without a legal basis and the required consent.

### Independent observer

The observer verifies the manifest and records a public anchor. The observer
does not receive the author's private signing key and does not have authority
to modify already published artifacts.

### External anchor

The external anchor is a third-party timestamp or append-only log that accepts
a Merkle root and returns a verifiable receipt.

Examples include an RFC 3161 time-stamping authority, a transparency log, or
another publicly auditable append-only service.

## Archive format

An archive manifest contains:

- project identifier;
- archive version;
- UTC creation time;
- ordered artifact list;
- each artifact's relative path, size, and SHA-256 digest;
- Merkle root;
- publication status;
- optional signer identifier;
- optional anchor identifier and receipt.

The manifest must be reproducible from the listed artifacts.

## Verification procedure

1. Download the artifact set and manifest.
2. Confirm each listed path is inside the archive boundary.
3. Confirm every artifact size and SHA-256 digest.
4. Recompute the sorted-hash Merkle root.
5. Confirm the Merkle root in the external anchor receipt.
6. Verify the anchor's timestamp and signature.
7. Record the verification result and the software version used.

## Required separation

The author key, observer key, and external anchor must be independent where
practical.

- Author key: signs the archive it created.
- Observer key: confirms review and observation.
- Anchor key: proves the anchor recorded the root at a known time.

A single private key must not perform all of these roles.

## Scope of claims

A successful verification proves only:

- the reviewed bytes match the manifest;
- the archive structure matches the manifest;
- where independently anchored, the Merkle root existed at the anchor time.

A successful verification does not prove:

- that a statement is true;
- that a document is authentic;
- that a claim about a person is accurate;
- that a decision was unbiased;
- that an artifact was legally obtained.

## Public and private records

Personal, legal, and restricted artifacts may use local or access-controlled
storage. Public manifests may contain only paths and cryptographic digests.
The observer must not copy, publish, or infer restricted content.
