# Security Policy

## Reporting a Vulnerability

Report suspected vulnerabilities privately to the repository owner. Do not publish secrets,
credentials, personal data, or exploit details in a public issue.

## Security Practices

- Keep `SECRET_KEY` and database credentials in environment variables.
- Never commit `.env` files or real credentials.
- Use HTTPS and a secret JWT key outside local development.
- Keep dependencies and the Python runtime updated.
