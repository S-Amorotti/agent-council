# Security Policy

## Supported Versions

| Version | Supported |
|---------|-----------|
| 0.1.x   | ✅        |

## Reporting a Vulnerability

Please **do not** open a public GitHub issue for security vulnerabilities.

Email **sean.amorotti@gmail.com** with:
- A description of the vulnerability
- Steps to reproduce
- Potential impact
- Any suggested fixes (optional)

You will receive an acknowledgement within 48 hours and a resolution within 90 days.

## Security Notes

- Agent Council mounts the Docker socket (`/var/run/docker.sock`) to spin up sandbox containers. This grants effective root on the host. Only run on trusted machines.
- The sandbox runs with `network_mode: none` and a 512 MB memory cap by default. Review `docker/sandbox.Dockerfile` before pre-installing additional packages.
- Never commit `.env` files. Use `.env.example` as a template.
