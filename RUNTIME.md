# Runtime Setup

## Host status

This project requires Python **3.9–3.13** for FE/BE version isolation. Docker Compose is the primary runtime when native interpreters are missing.

## Docker (primary)

1. Install Docker Desktop and ensure the engine is running.
2. From the repo root of a version branch:

```bash
docker compose build
docker compose up -d
```

3. Validate:

```bash
python run_combined_crawler.py --mode docker
```

Frontend container uses the branch FE Python image. Backend container uses the branch BE Python image.

## Native interpreters (optional fallback)

### Windows (pyenv-win)

```powershell
# Install pyenv-win if needed, then:
pyenv install 3.9.13
pyenv install 3.10.11
pyenv install 3.11.9
pyenv install 3.12.7
pyenv install 3.13.1
```

Or install official Python installers for 3.9–3.13 so `py -3.9` … `py -3.13` work.

Then:

```bash
python run_combined_crawler.py --mode native
```

The runner resolves `py -<FE>` for frontend and `py -<BE>` for backend and will not reuse one interpreter for both sides when both are available.

## Notes

- Do not silently upgrade/downgrade assigned FE/BE versions.
- If only a newer host Python exists (e.g. 3.14), use Docker for validation and report native version gaps clearly.
