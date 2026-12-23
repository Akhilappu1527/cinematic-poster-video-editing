# Publishing cinematic-poster-checker to PyPI

Publishing to PyPI is what turns installs into counted downloads and lets
other projects depend on `cinematic-poster-checker>=0.1.0` instead of a
Git URL. Only the account owner can do the account steps.

## One-time account setup (owner)

1. Create an account at <https://pypi.org/account/register/> and verify email.
2. Enable two-factor authentication (required for publishing).
3. Create a project-scoped API token after first upload, or use Trusted
   Publishing (recommended): PyPI → Publishing → add GitHub publisher for
   owner `Akhilappu1527`, repo `cinematic-poster-video-editing`,
   workflow `publish.yml`, environment `pypi`.

## Build and check locally

```bash
python -m pip install --upgrade build twine
python -m build
python -m twine check dist/*
```

## Test upload (TestPyPI first)

```bash
python -m twine upload --repository testpypi dist/*
pip install --index-url https://test.pypi.org/simple/ cinematic-poster-checker
poster-check --help
```

## Real upload

```bash
python -m twine upload dist/*
```

Enter `__token__` as username and the API token as password when prompted.
Never commit the token to the repo.

## After publishing

1. Update companion repos' `requirements.txt` from the Git URL pin to
   `cinematic-poster-checker>=0.1.0`.
2. Add the PyPI badge/link to README.
3. Announce the release; downloads and dependents only grow from real use.
