# Task 5 — Threadline Private Messaging

A React messaging client, Flask-SocketIO real-time backend and persistent SQLite database. Register accounts and invite a known username to start a private direct message, or create an invitation-only group. Recipients accept or decline invitation requests. Unaccepted or unrelated accounts cannot discover or enter the conversation, read its history, send messages or receive its socket events.

## Run locally

```bash
# Install the root requirements-dev.txt first
cd Python-Task5-ChatApplication
python app.py
```

Open http://127.0.0.1:5000. Register two test accounts in separate browser profiles. Start a direct message in one profile by entering the second username, accept the invitation in the other, and exchange chat messages. Create a private group, invite a registered username, and accept. History persists after refresh and server restart. Leave a conversation to revoke access to its history. Emoji: `:smile:`, `:thumbsup:`, `:heart:`, `:wave:`.

React JSX: `frontend/App.jsx`. Rebuild from repo root with `npm ci && npm run build`. The Socket.IO browser client is included with its MIT license. SQLite files and local encryption key are created at runtime and ignored by Git.

## Security and data handling

- Accounts use salted Werkzeug password hashes; passwords are never saved as plaintext. Login and registration are rate-limited.
- CSRF protection on state-changing HTTP requests, HttpOnly/SameSite cookies, secure cookies in production, same-origin Socket.IO, payload validation, per-user rate limits, parameterized SQL, React escaping, restrictive security headers.
- Every conversation join and message send checks server-side membership. Messages are delivered only to current authorized members' sockets. An invitation can only be accepted by its intended recipient.
- Message bodies are encrypted at rest using standard authenticated Fernet encryption from the Python cryptography library. SQLite retains conversation membership, timestamps and account metadata; these are not encrypted. The server holds the key and decrypts messages for authorized users. **This is not end-to-end encryption.** A compromised or malicious server operator could read messages, and recipients can copy their messages. This project is not independently security-audited.
- Local mode generates an ignored, persistent key file alongside the database. Preserve both safely; losing the key means losing access to message history. Never commit the key or database.
- For production, require trusted HTTPS, stable random session secret, dedicated encryption key, persistent disk and access-controlled backups. Do not use a development server or untrusted deployment for real conversations. Avoid sensitive or highly confidential exchanges until independently reviewed. No anonymous discovery, no public chat rooms.
- SQLite/WAL and single threaded production worker are intended for a modest-size deployment. Multi-instance scaling needs a managed database and Socket.IO message queue; memory rate limits currently reset on restart. Password reset, device management, abuse reporting, account deletion, and audited E2E encryption are not implemented.

## Production deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for the Docker Compose and TLS setup. The repository contains the code and static frontend bundles; GitHub Pages cannot execute Flask or maintain SQLite. A reachable server with its own domain and persistent volume is required before remote users can chat.

## Captured browser output

![Actual application screenshot](evidence/two-users.png)
