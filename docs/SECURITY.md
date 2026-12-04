# Security Notes

CivicFlow includes local password hashing, session-token hashing, same-origin write protection, secure response headers, input validation, role checks, audit logging, database transactions and attachment validation.

The local demo server binds to loopback by default. Do not expose the development configuration to an untrusted network or store real sensitive personal data in the demo database.

The Docker image runs as UID/GID `10001`. New named volumes inherit the writable data-directory ownership. Before upgrading an existing root-owned named volume, back it up and change its ownership with `docker run --rm -v <volume-name>:/data busybox chown -R 10001:10001 /data`.
