$ErrorActionPreference = "Stop"
python -m pip install -r requirements-dev.txt
if ($LASTEXITCODE -ne 0) { throw "Dependency installation failed" }
python -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw "Tests failed" }
python -m PyInstaller --noconfirm --clean --windowed --onedir --icon assets/icon.ico --add-data "assets;assets" --name ENDPROGRAMING main.py
if ($LASTEXITCODE -ne 0) { throw "Build failed" }
Compress-Archive -Path dist/ENDPROGRAMING -DestinationPath ENDPROGRAMING-Windows.zip -Force
Write-Host "Created ENDPROGRAMING-Windows.zip"
