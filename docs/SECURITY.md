# Security Notes

CivicFlow includes local password hashing, session-token hashing, same-origin write protection, secure response headers, input validation, role checks, audit logging, database transactions and attachment validation.

The local demo server binds to loopback by default, and Docker Compose publishes it only on host loopback. The container still listens on all interfaces internally; avoid overriding the host binding or exposing the development configuration to an untrusted network. Do not store real sensitive personal data in the demo database.
