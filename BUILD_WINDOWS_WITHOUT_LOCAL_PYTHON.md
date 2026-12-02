# Build Silent Voice for Windows without installing Python on your PC

This package contains a Windows GitHub Actions workflow. It builds `SilentVoice.exe` on a hosted Windows runner, so Python is not installed on your computer. **It does not include a prebuilt `.exe`**; the executable is created after you run the workflow.

## Steps
1. Sign in to GitHub and create a new repository (for example, `silentvoice-website`).
2. Upload the contents of this folder to the repository, preserving the `.github/workflows/build-windows.yml` path. Include `app.py`, `requirements.txt`, `templates/`, and `static/` at the repository root.
3. Open the repository's **Actions** tab, choose **Build Silent Voice for Windows**, and click **Run workflow**.
4. Wait for the workflow to finish successfully. Open that run and download the **SilentVoice-Windows-EXE** artifact.
5. Extract the downloaded artifact ZIP and double-click `SilentVoice.exe`. It starts the local web server. Open `http://127.0.0.1:5000` in your browser.

## Data location
The packaged app stores its SQLite database and AES key under `%LOCALAPPDATA%\SilentVoice` so they persist between launches. Keep `secret.key` safe; losing it makes saved complaint text unreadable.

## Notes
- The executable is built on a hosted Windows machine; this environment cannot run a Windows `.exe` to independently verify it. The workflow's successful build is the first verification step.
- This is a local classroom prototype. Do not expose it to the internet or enter real sensitive complaints.
- Demo administrator credentials are `admin` / `Admin123!`; change them before any non-demo use.
