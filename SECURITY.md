# Security Policy

## Supported versions

This is a documentation and playbook project. The `main` branch is the only
supported version.

## Reporting a vulnerability

If you find a security issue — for example a workflow that could leak secrets,
or instructions that could lead users to run unsafe code — please report it
privately:

1. Use GitHub's private vulnerability reporting on this repository
   (Security tab → Report a vulnerability), if enabled.
2. Otherwise open an issue titled `Security` **without** exploit details and a
   maintainer will follow up for details privately.

Please do not publish exploit details before a fix is available. We aim to
acknowledge reports within 7 days.

## Safe usage

- Never commit API keys, tokens, or credentials to this repository.
- Review any third-party tool or script before running it.
- Keep GitHub Actions permissions minimal (`permissions: read-all` by default).
