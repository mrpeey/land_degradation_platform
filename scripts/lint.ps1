param([switch]$Check)

# Run ruff and black (check mode with -Check)
if ($Check) {
  ruff check .
  black --check .
} else {
  ruff check .
  black .
}
