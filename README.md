# Silent Voice — Windows executable build kit

This is a build-ready version of the Silent Voice Flask website. It includes a GitHub Actions workflow that builds a Windows single-file executable on a hosted Windows runner, so you do not need Python installed locally.

Follow `BUILD_WINDOWS_WITHOUT_LOCAL_PYTHON.md` to create and download `SilentVoice.exe`.

The app uses `%LOCALAPPDATA%\SilentVoice` for its database and encryption key, so those files persist when the executable is restarted.
