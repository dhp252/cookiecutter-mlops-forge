# APAC Minority Report Q&A

Q&A part for Minority Report

## Installation

This project uses `uv` as the recommended Python package installer and environment manager.

### Production

#### Linux/macOS
```bash
make prod
```

#### Windows
From Command Prompt:
```cmd
build prod
```

From PowerShell:
```powershell
.\build.ps1 prod
```
## Development

### Setting up Development Environment

For development work, you'll need additional dependencies and pre-commit hooks:

#### Linux/macOS
```bash
make dev
```

#### Windows
From Command Prompt:
```cmd
build dev
```

From PowerShell:
```powershell
.\build.ps1 dev
```

### Development Commands
This project uses pre-commit hooks to enforce code quality. The following commands are available for development:

#### Linux/macOS (using Makefile)

```bash
# Run style checks and fixes
make style

# Run tests
make test

# Clean project (remove build artifacts, cache, etc.)
make clean

# Build package
make dist
```

#### Windows

From Command Prompt:
```cmd
# Run style checks and fixes
build style

# Run tests
build test

# Clean project (remove build artifacts, cache, etc.)
build clean

# Build package
build dist
```

From PowerShell:
```powershell
# Run style checks and fixes
.\build.ps1 style

# Run tests
.\build.ps1 test

# Clean project (remove build artifacts, cache, etc.)
.\build.ps1 clean

# Build package
.\build.ps1 dist
```

Run `make help` (Linux/macOS) or `build help`/`.\build.ps1 help` (Windows) to see all available commands.

## License

Not open source
