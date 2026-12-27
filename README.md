# ENDPROGRAMING

## Local AI without an API key

Install and open [Ollama for Windows](https://ollama.com/download/windows).
In ENDPROGRAMING, open **AI settings**, keep Ollama selected, and choose
**Download local model**. The default qwen2.5-coder:3b model needs disk space
and RAM. After downloading, select **Test connection**, then use AI tutor.
Local inference speed depends on your computer. OpenAI remains optional.
Windows code execution now hides subprocess console windows.

Version 1.2 separates Workspace, AI tutor, Problem search, Code tools,
Progress and AI settings into dedicated sidebar sections. Open AI settings,
enter your own API key, and select Test connection. The key is held in memory
for the current session. The test checks model visibility for your account.

Version 1.1 adds a dark desktop theme, sidebar navigation, live task indicators,
and separate editor buffers for Python and C++. Use Ctrl+K to open problem search
and Ctrl+Enter to run code in the workspace.

![ENDPROGRAMING logo](assets/logo.svg)

A Windows-friendly desktop study workspace for competitive programming. Practice in Python or C++, import problem statements, and learn with a hint-first AI tutor.

## Install from GitHub

1. Open this repository's **Releases** page.
2. Download `ENDPROGRAMING-Setup.exe` from the latest release and run it.
3. Install Python if you want to run Python code, and install a C++ compiler with `g++` on PATH for C++ execution.
4. For AI tutoring, create an [OpenAI API key](https://platform.openai.com/api-keys). Open **AI settings** in the app and enter your key and model. The key stays in memory for the current session. API billing is separate from ChatGPT.

The portable ZIP is also available. Extract the entire folder before launching `ENDPROGRAMING.exe`. Unsigned builds may trigger Windows SmartScreen. Verify the release source before running.

## Run from source

Use Python 3.12 and PowerShell.

~~~powershell
git clone https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
cd YOUR-REPOSITORY
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:OPENAI_API_KEY = "your-key"
.\.venv\Scripts\python.exe main.py
~~~

If the project is in a subfolder, change into that folder first. You can use the app without an API key for local coding, imports and progress tracking. Never commit your key. Set `CPSTUDY_MODEL` to override the default model name with one available to your account.

## How to study

1. Search the Codeforces catalog, import a Codeforces problem link or a text-based PDF, or paste a statement.
2. Try an approach in the editor. Select Python or C++ and enter sample input.
3. Run your code and try additional inputs. Save code to keep your work.
4. Request Hint 1 and Hint 2 as needed. Explain gives a walkthrough and quiz. Solution reveals complete code in both languages.
5. Use Review code for feedback, and Load solution code to place the selected language's answer in the editor.
6. Save progress with a topic and status. Review notes in Progress or export the current study session as PDF.

## Features and limits

- Codeforces search uses its public problem catalog and caches it for one hour. Results are limited to 250 per search. Statement import depends on Codeforces page availability.
- For LeetCode, CodeChef, AtCoder and other sites, copy a statement you are permitted to use and paste it into the workspace. Automatic imports currently support Codeforces only.
- PDF import extracts text. Scanned PDFs need OCR before import.
- AI explanations and code can be wrong. Check sample and edge cases and verify complexity. AI requests send the problem and, for code review, your code and output to the configured API.
- Local execution runs with your user permissions. Use only code you trust. Time limits are provided, but the runner is not a sandbox and does not enforce memory limits. Do not use it to run unknown submissions.
- The packaged app uses an installed Python on PATH for Python execution. C++ requires `g++` on PATH. Source runs use the current Python interpreter.
- Progress and the search cache are stored in the user's local application data directory under `ENDPROGRAMING`.

## Build and release on GitHub

To upload a new local repository from the project folder, replace the URL below with your GitHub repository URL. Create an empty repository on GitHub first.

~~~powershell
git init
git add .
git commit -m "Initial ENDPROGRAMING release"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
~~~

For an existing repository, use its existing Git checkout and copy these project files into it before committing. Check `git status` before pushing.

1. Create a GitHub repository and push these files to its root.
2. Open **Actions → Windows build → Run workflow** to build and download a test artifact.
3. To publish a release, push a version tag such as `v1.0.0`. The workflow builds the Windows app and installer and attaches both to a GitHub Release. Repository Actions must have permission to write releases.

~~~powershell
git tag v1.0.0
git push origin v1.0.0
~~~

## Build locally

~~~powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --windowed --onedir --icon assets/icon.ico --add-data "assets;assets" --name ENDPROGRAMING main.py
~~~

The executable is in `dist\ENDPROGRAMING`. To build the installer, install Inno Setup 6 and compile `installer.iss` with ISCC. The GitHub workflow handles both steps. The local `build-windows.ps1` script builds the portable ZIP using the active Python environment.

## Project layout

- `cpstudy/app.py` — desktop interface and background tasks
- `cpstudy/core.py` — AI, imports, execution, search and progress storage
- `tests/` — standard-library unit tests
- `installer.iss` — per-user Windows installer
- `.github/workflows/windows-release.yml` — automated build and release

## License

MIT. See `LICENSE`. Third-party packages and problem statements retain their respective licenses and terms.
