# Host Threadline for real remote users

The repository is not itself a chat server. Deploy on a Linux host you control with Docker and Compose, a real DNS hostname pointing to the server, and ports 80/443 open. A server and persistent disk may incur costs. Do not create paid accounts without approval.

1. Clone `OIBSIP` on the host and enter `Python-Task5-ChatApplication`.
2. Generate a strong session secret and an independent message encryption key in a trusted local shell (do not share output or put output in Git):
   ```bash
   python -c "import secrets; print(secrets.token_hex(32))"
   python -m pip install cryptography
   python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
   ```
3. Copy `.env.example` to `.env`, set your actual DNS name, and put the generated keys in `CHAT_SECRET` and `CHAT_DATA_KEY`. Restrict access to the file, keep a separate secure backup of the encryption key, and never commit it.
4. Run `docker compose up -d --build`. Caddy terminates HTTPS and proxies normal HTTP and WebSocket traffic to the single Gunicorn threaded worker on the internal network. Do not publish port 8000 directly.
5. Verify the actual HTTPS URL, registration/login, message exchange and invite isolation across two separate devices/networks. Restart the container and confirm data persists. Inspect `docker compose logs --tail 100` for errors.
6. Maintain encrypted, access-controlled backups of SQLite using SQLite's backup mechanism or a quiesced volume. Back up the encryption key separately. Test restoration before relying on the service. Never publish data or logs containing private messages.

This is a deployment template, not a claim of a live remote service. HTTPS termination, cross-device connectivity, resource limits, monitoring, independent security review and backup recovery must be verified on the actual server. Gunicorn supports one threaded Socket.IO worker here. Caddy needs a reachable hostname and DNS validation/HTTP ports to obtain TLS certificates. See [Flask-SocketIO deployment documentation](https://flask-socketio.readthedocs.io/en/stable/deployment.html) and the [OWASP WebSocket security guidance](https://cheatsheetseries.owasp.org/cheatsheets/WebSocket_Security_Cheat_Sheet.html). You can use established end-to-end-encrypted messaging services for highly sensitive conversations.
