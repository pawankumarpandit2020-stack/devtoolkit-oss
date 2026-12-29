# Security policy

## Reporting a vulnerability

Please do not publish exploitable details in a public issue. Use GitHub's **Report a vulnerability** option on the repository Security tab when available. If it is unavailable, contact a repository maintainer privately through GitHub and include a concise description, impact, and reproduction steps. Avoid attaching secrets or private repository contents.

Maintainers will acknowledge reports as soon as practical, investigate privately, and coordinate a fix and disclosure with the reporter. No response-time or support guarantee is made for this early-stage project.

## Security design

DevToolkit reads repository files as data and does not execute build tools, package managers, hooks, or scripts. GitHub tokens are accepted only from environment variables and sent as authorization headers. Do not put tokens in command arguments, configuration files, reports, or issue descriptions. Reports may contain repository names and dependency declarations; review them before sharing.

The tool is not a vulnerability scanner and does not certify repository safety.
