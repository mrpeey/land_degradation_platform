param()

# Install pre-commit as a local dev tool and set up the git hook
python -m pip install pre-commit
pre-commit install
Write-Host "pre-commit installed and hook configured."