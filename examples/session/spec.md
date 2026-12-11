# Session revocation

REQ-REVOKE — When an authenticated user revokes their own active session, the system SHALL reject subsequent authenticated requests using that session credential.

INV-AUTH — The system MUST NOT authorize a request using a revoked credential.
