param (
    [Parameter(Position=0)]
    [string]$Target = "help"
)

# Define variables similar to the Makefile
$VENV_BIN = Join-Path (Get-Location) ".venv\Scripts"
$PYTEST = Join-Path $VENV_BIN "pytest.exe"
$PRE_COMMIT = Join-Path $VENV_BIN "pre-commit.exe"
$PIP = Join-Path $VENV_BIN "pip.exe"
$RUFF = Join-Path $VENV_BIN "ruff.exe"
$UV_DIR = Join-Path $env:USERPROFILE ".local\bin"
$UV = Join-Path $UV_DIR "uv.exe"

# Define help functions
function Show-Help {
    $helpText = @"
Available targets:

help                 Show this help message
clean                Remove all build, test, coverage and Python artifacts
clean-build          Remove build artifacts
clean-pyc            Remove Python file artifacts
clean-test           Remove test and coverage artifacts
clean-env            Remove all virtualenv artifacts
style                Check style with ruff
test                 Run tests quickly with the default Python
dist                 Builds source and wheel package
install_uv           Install uv if not available
dev                  Set up python environment with uv (preferred method)
prod                 Set up python environment for production with uv
"@
    Write-Host $helpText
}

# Define targets
function Clean-Build {
    Write-Host "Cleaning build artifacts..."
    if (Test-Path "build") { Remove-Item -Recurse -Force "build" }
    if (Test-Path "dist") { Remove-Item -Recurse -Force "dist" }
    if (Test-Path ".eggs") { Remove-Item -Recurse -Force ".eggs" }
    Get-ChildItem -Path . -Recurse -Include "*.egg-info" | Remove-Item -Recurse -Force
    Get-ChildItem -Path . -Recurse -Include "*.egg" | Remove-Item -Recurse -Force
}

function Clean-Pyc {
    Write-Host "Cleaning Python file artifacts..."
    Get-ChildItem -Path . -Recurse -Include "*.pyc" | Remove-Item -Force
    Get-ChildItem -Path . -Recurse -Include "*.pyo" | Remove-Item -Force
    Get-ChildItem -Path . -Recurse -Include "*~" | Remove-Item -Force
    Get-ChildItem -Path . -Directory -Recurse -Include "__pycache__" | Remove-Item -Recurse -Force
}

function Clean-Test {
    Write-Host "Cleaning test artifacts..."
    if (Test-Path ".tox") { Remove-Item -Recurse -Force ".tox" }
    if (Test-Path ".coverage") { Remove-Item -Force ".coverage" }
    if (Test-Path "htmlcov") { Remove-Item -Recurse -Force "htmlcov" }
    if (Test-Path ".pytest_cache") { Remove-Item -Recurse -Force ".pytest_cache" }
}

function Clean {
    Write-Host "Cleaning all artifacts..."
    Clean-Build
    Clean-Pyc
    Clean-Test
}

function Clean-Env {
    Write-Host "Removing virtual environment..."
    if (Test-Path ".venv") { Remove-Item -Recurse -Force ".venv" }
}

function Style {
    Write-Host "Running style checks and fixes..."
    & $RUFF check --fix .
}

function Test {
    Write-Host "Running tests..."
    & $PYTEST --maxfail=1 --disable-warnings
}

function Dist {
    Write-Host "Building package..."
    Clean
    python -m build
}

function Install-Uv {
    Write-Host "Checking if uv is installed..."
    $uvExists = $false
    try {
        $null = & uv --version
        $uvExists = $true
    } catch {
        $uvExists = $false
    }

    if (-not $uvExists) {
        Write-Host "Installing uv..."
        Invoke-WebRequest -Uri "https://astral.sh/uv/install.ps1" -OutFile "install_uv.ps1"
        & .\install_uv.ps1
        Remove-Item "install_uv.ps1"
    }
    Write-Host "uv is installed"
}

function Dev {
    Write-Host "Setting up development environment with uv..."
    Clean-Env
    Install-Uv

    Write-Host "Creating virtual environment..."
    & uv venv .venv

    Write-Host "Installing dependencies..."
    & uv pip install -e ".[dev]"
    & uv pip install pre-commit

    Write-Host "Setting up pre-commit hooks..."
    & $PRE_COMMIT install

    Write-Host "Development environment setup complete!"
}

function Prod {
    Write-Host "Setting up production environment with uv..."
    Clean-Env
    Install-Uv

    Write-Host "Creating virtual environment..."
    & uv venv .venv

    Write-Host "Installing dependencies..."
    & uv pip install .

    Write-Host "Production environment setup complete!"
}

# Execute the selected target
switch ($Target) {
    "help" { Show-Help }
    "clean" { Clean }
    "clean-build" { Clean-Build }
    "clean-pyc" { Clean-Pyc }
    "clean-test" { Clean-Test }
    "clean-env" { Clean-Env }
    "style" { Style }
    "test" { Test }
    "dist" { Dist }
    "install_uv" { Install-Uv }
    "dev" { Dev }
    "prod" { Prod }
    default {
        Write-Host "Unknown target: $Target"
        Show-Help
    }
}
