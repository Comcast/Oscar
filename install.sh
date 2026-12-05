#!/usr/bin/env bash
# Copyright 2026 Comcast Cable Communications Management, LLC
# SPDX-License-Identifier: Apache-2.0
set -euo pipefail

REPO_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$REPO_ROOT"

BUILD_OSCAR_JAR=0
DEVELOPMENT_SETUP=0
PYTHON_SETUP=0
PYTHON_CHECK=0
PYTHON_DRY_RUN=0
PYTHON_OFFLINE=0
PYTHON_WHEELHOUSE=""

usage() {
  cat <<'EOF'
Usage: ./install.sh [options]

Options:
  -b, --build-oscar-jar   Build a local oscar.jar after dependency install
  -d, --development       Install developer tooling prerequisites (gh, python3, nodejs, npm)
      --python            Set up only project-local Python runtime dependencies
      --check             Read-only Python readiness (with --python)
      --dry-run           Read-only Python setup plan (with --python)
      --offline           Resolve Python dependencies only from --wheelhouse
      --wheelhouse PATH   Existing directory of compatible dependency wheels
  -h, --help              Show this help message

--development includes JPype1, packaging, wheel-build and style tools in
.venv-python-build. Python setup always requires prebuilt wheels and never
silently compiles native dependencies. Maven-only builds do not require Python.
Use --python --development for Python tools without other host provisioning.
EOF
}

while [ $# -gt 0 ]; do
  case "$1" in
    -b|--build-oscar-jar)
      BUILD_OSCAR_JAR=1
      ;;
    -d|--development)
      DEVELOPMENT_SETUP=1
      ;;
    --python)
      PYTHON_SETUP=1
      ;;
    --check)
      PYTHON_CHECK=1
      ;;
    --dry-run)
      PYTHON_DRY_RUN=1
      ;;
    --offline)
      PYTHON_OFFLINE=1
      ;;
    --wheelhouse)
      if [[ $# -lt 2 || -z "$2" ]]; then
        echo "--wheelhouse requires PATH" >&2
        exit 2
      fi
      PYTHON_WHEELHOUSE="$2"
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 1
      ;;
  esac
  shift
done

# Validate every option before any host setup or dependency transaction.
if [[ "$PYTHON_CHECK" -eq 1 && "$PYTHON_DRY_RUN" -eq 1 ]]; then
  echo "--check and --dry-run are mutually exclusive" >&2
  exit 2
fi
if [[ "$PYTHON_SETUP" -eq 0 && ( "$PYTHON_CHECK" -eq 1 || "$PYTHON_DRY_RUN" -eq 1 ) ]]; then
  echo "Inspection modes require --python" >&2
  exit 2
fi
if [[ "$PYTHON_OFFLINE" -eq 1 && -z "$PYTHON_WHEELHOUSE" ]]; then
  echo "--offline requires --wheelhouse PATH" >&2
  exit 2
fi
if [[ -n "$PYTHON_WHEELHOUSE" && ! -d "$PYTHON_WHEELHOUSE" ]]; then
  echo "--wheelhouse must be an existing directory" >&2
  exit 2
fi
if [[ "$PYTHON_SETUP" -eq 0 && "$DEVELOPMENT_SETUP" -eq 0 && ( "$PYTHON_OFFLINE" -eq 1 || -n "$PYTHON_WHEELHOUSE" ) ]]; then
  echo "Python dependency options require --python or --development" >&2
  exit 2
fi

setup_python_environment() {
  local -a arguments=()
  if [[ "$DEVELOPMENT_SETUP" -eq 1 ]]; then
    arguments+=(--development)
  fi
  if [[ "$PYTHON_CHECK" -eq 1 ]]; then
    arguments+=(--check)
  fi
  if [[ "$PYTHON_DRY_RUN" -eq 1 ]]; then
    arguments+=(--dry-run)
  fi
  if [[ "$PYTHON_OFFLINE" -eq 1 ]]; then
    arguments+=(--offline)
  fi
  if [[ -n "$PYTHON_WHEELHOUSE" ]]; then
    arguments+=(--wheelhouse "$PYTHON_WHEELHOUSE")
  fi
  if ! command -v python3 >/dev/null 2>&1; then
    echo "Install CPython 3.10+ and venv support first" >&2
    return 1
  fi
  python3 -B "$REPO_ROOT/tools/python/setup_environment.py" "${arguments[@]}"
}

if [[ "$PYTHON_SETUP" -eq 1 ]]; then
  if [[ "$BUILD_OSCAR_JAR" -eq 1 ]]; then
    echo "Use separate --python and --build-oscar-jar invocations" >&2
    exit 2
  fi
  setup_python_environment
  exit $?
fi

get_java_major() {
  if ! command -v java >/dev/null 2>&1; then
    return 1
  fi
  java -version 2>&1 | head -n1 | sed -E 's/.*"([0-9]+).*/\1/'
}

get_javac_major() {
  if ! command -v javac >/dev/null 2>&1; then
    return 1
  fi
  javac -version 2>&1 | head -n1 | sed -E 's/.* ([0-9]+).*/\1/'
}

verify_jdk21() {
  local java_major
  local javac_major

  java_major="$(get_java_major || true)"
  if [ -z "${java_major:-}" ]; then
    echo "Java is not on PATH after install."
    return 1
  fi
  if [ "${java_major}" != "21" ]; then
    echo "Java is installed but not version 21 (detected ${java_major})."
    return 1
  fi

  javac_major="$(get_javac_major || true)"
  if [ -z "${javac_major:-}" ]; then
    echo "JDK 21 is required, but 'javac' is not on PATH."
    return 1
  fi
  if [ "${javac_major}" != "21" ]; then
    echo "JDK is installed but not version 21 (detected ${javac_major})."
    return 1
  fi

  java -version
  javac -version
}

configure_local_tool_paths() {
  local env_file="${HOME}/.oscar-env"
  local marker_start="# >>> oscar local tools >>>"
  local marker_end="# <<< oscar local tools <<<"

  cat > "${env_file}" <<'EOF'
#!/usr/bin/env bash
if [ -d "${HOME}/.local/temurin-21/bin" ]; then
  export JAVA_HOME="${HOME}/.local/temurin-21"
  case ":${PATH}:" in
    *":${JAVA_HOME}/bin:"*) ;;
    *) export PATH="${JAVA_HOME}/bin:${PATH}" ;;
  esac
fi

if [ -d "${HOME}/.local/node-20/bin" ]; then
  case ":${PATH}:" in
    *":${HOME}/.local/node-20/bin:"*) ;;
    *) export PATH="${HOME}/.local/node-20/bin:${PATH}" ;;
  esac
fi
EOF
  chmod +x "${env_file}"

  for shell_rc in "${HOME}/.bashrc" "${HOME}/.profile"; do
    touch "${shell_rc}"
    if ! grep -Fq "${marker_start}" "${shell_rc}"; then
      {
        echo ""
        echo "${marker_start}"
        echo "[ -f \"${env_file}\" ] && . \"${env_file}\""
        echo "${marker_end}"
      } >> "${shell_rc}"
    fi
  done

  # Apply to current shell process for immediate script use.
  # shellcheck source=/dev/null
  . "${env_file}"
}

install_local_jdk21() {
  local jdk_base="${HOME}/.local/temurin-21"
  local jdk_tgz="${HOME}/.local/temurin21.tgz"
  local url="https://api.adoptium.net/v3/binary/latest/21/ga/linux/x64/jdk/hotspot/normal/eclipse"

  if [ -x "${jdk_base}/bin/javac" ]; then
    return 0
  fi

  mkdir -p "${HOME}/.local"
  if command -v curl >/dev/null 2>&1; then
    curl -fsSL "$url" -o "$jdk_tgz"
  else
    wget -qO "$jdk_tgz" "$url"
  fi

  tar -xzf "$jdk_tgz" -C "${HOME}/.local"
  rm -f "$jdk_tgz"

  local extracted_dir
  extracted_dir="$(find "${HOME}/.local" -maxdepth 1 -type d -name 'jdk-21*' | head -n1 || true)"
  if [ -n "${extracted_dir:-}" ] && [ ! -d "$jdk_base" ]; then
    mv "$extracted_dir" "$jdk_base"
  fi
}

ensure_maven() {
  "$REPO_ROOT/mvnw" --version
}

ensure_snmptranslate() {
  if command -v snmptranslate >/dev/null 2>&1; then
    snmptranslate -V 2>/dev/null || true
    return 0
  fi

  if [ "$(uname -s 2>/dev/null || echo "")" = "Linux" ]; then
    if command -v sudo >/dev/null 2>&1 && sudo -n true 2>/dev/null; then
      sudo apt-get update -y
      sudo apt-get install -y snmp
    fi
  fi

  if command -v snmptranslate >/dev/null 2>&1; then
    snmptranslate -V 2>/dev/null || true
    return 0
  fi

  echo "Net-SNMP (snmptranslate) is required but could not be auto-installed." >&2
  echo "Install package 'snmp' and re-run: ./install.sh" >&2
  return 1
}

ensure_github_cli() {
  if command -v gh >/dev/null 2>&1; then
    gh --version
    return 0
  fi

  if ! command -v apt-get >/dev/null 2>&1; then
    echo "GitHub CLI (gh) requires apt-get for automatic installation." >&2
    echo "Install gh, then re-run: ./install.sh --development" >&2
    return 1
  fi

  local -a privilege_command=()
  if [ "${EUID}" -ne 0 ]; then
    if ! command -v sudo >/dev/null 2>&1; then
      echo "Install gh as an administrator: apt-get install gh" >&2
      return 1
    fi
    privilege_command=(sudo)
  fi

  "${privilege_command[@]}" apt-get update
  "${privilege_command[@]}" apt-get install -y gh
  gh --version
}

python_development_prerequisites_ready() {
  if ! command -v python3 >/dev/null 2>&1; then
    return 1
  fi
  python3 -B -c 'import sys, venv, ensurepip; sys.exit(0 if sys.version_info >= (3, 10) else 1)' >/dev/null 2>&1
}

ensure_python3() {
  if python_development_prerequisites_ready; then
    python3 --version
    return 0
  fi

  if [[ "$(uname -s 2>/dev/null || echo "")" == "Linux" ]] && command -v apt-get >/dev/null 2>&1; then
    local -a privilege_command=()
    if [[ "$EUID" -ne 0 ]]; then
      if ! command -v sudo >/dev/null 2>&1 || ! sudo -n true 2>/dev/null; then
        echo "Install CPython 3.10+ and python3-venv, then re-run --development" >&2
        return 1
      fi
      privilege_command=(sudo)
    fi
    "${privilege_command[@]}" apt-get update -y
    "${privilege_command[@]}" apt-get install -y python3 python3-venv
    if python_development_prerequisites_ready; then
      python3 --version
      return 0
    fi
  fi

  echo "CPython 3.10+ with venv/ensurepip is required for --development." >&2
  echo "Install python3 and python3-venv, then re-run ./install.sh --development" >&2
  return 1
}

get_node_major() {
  if ! command -v node >/dev/null 2>&1; then
    return 1
  fi
  node -v | sed -E 's/^v([0-9]+).*/\1/'
}

install_local_node20() {
  local node_base="${HOME}/.local/node-20"
  local node_tgz="${HOME}/.local/node20.tar.xz"
  local shasums_url="https://nodejs.org/dist/latest-v20.x/SHASUMS256.txt"
  local tar_name=""
  local url=""

  if [ -x "${node_base}/bin/node" ]; then
    return 0
  fi

  mkdir -p "${HOME}/.local"
  if command -v curl >/dev/null 2>&1; then
    tar_name="$(curl -fsSL "$shasums_url" | awk '/linux-x64.tar.xz$/ {print $2; exit}')"
  else
    tar_name="$(wget -qO- "$shasums_url" | awk '/linux-x64.tar.xz$/ {print $2; exit}')"
  fi

  if [ -z "${tar_name:-}" ]; then
    echo "Unable to resolve latest Node 20 Linux tarball from ${shasums_url}" >&2
    return 1
  fi

  url="https://nodejs.org/dist/latest-v20.x/${tar_name}"
  if command -v curl >/dev/null 2>&1; then
    curl -fsSL "$url" -o "$node_tgz"
  else
    wget -qO "$node_tgz" "$url"
  fi

  tar -xJf "$node_tgz" -C "${HOME}/.local"
  rm -f "$node_tgz"

  local extracted_dir
  extracted_dir="$(find "${HOME}/.local" -maxdepth 1 -type d -name 'node-v20.*-linux-x64' | sort | tail -n1 || true)"
  if [ -n "${extracted_dir:-}" ] && [ ! -d "$node_base" ]; then
    mv "$extracted_dir" "$node_base"
  fi
}

ensure_node20() {
  local major
  major="$(get_node_major || true)"
  if [ -n "${major:-}" ] && [ "$major" -ge 20 ]; then
    return 0
  fi

  if [ "$(uname -s 2>/dev/null || echo "")" = "Linux" ]; then
    # Ubuntu apt may provide Node 12; install local Node 20 for markdownlint-cli2 compatibility.
    install_local_node20
    export PATH="${HOME}/.local/node-20/bin:${PATH}"
    major="$(get_node_major || true)"
    if [ -n "${major:-}" ] && [ "$major" -ge 20 ]; then
      return 0
    fi
  fi

  echo "Node.js >=20 is required for markdownlint-cli2." >&2
  return 1
}

ensure_markdownlint() {
  ensure_node20

  if command -v markdownlint-cli2 >/dev/null 2>&1; then
    markdownlint-cli2 --version >/dev/null
    echo "markdownlint-cli2 available"
    return 0
  fi

  if command -v npx >/dev/null 2>&1; then
    npx -y markdownlint-cli2 --version >/dev/null
    echo "markdownlint-cli2 available via npx"
    return 0
  fi

  echo "markdown checker setup failed: markdownlint-cli2 unavailable after Node setup." >&2
  return 1
}

build_oscar_jar() {
  echo "Building oscar.jar ..."
  ./mvnw -q -DskipTests package

  local source_jar=""
  source_jar="$(find dist target -maxdepth 1 -type f -name '*-all.jar' | head -n1 || true)"

  if [ -z "${source_jar}" ]; then
    echo "Build completed, but shaded jar was not found in dist/ or target/." >&2
    return 1
  fi

  ln -sf "${source_jar}" oscar.jar
  ln -sf "${source_jar}" latest-build
  echo "Linked oscar.jar -> ${source_jar}"
  echo "Linked latest-build -> ${source_jar}"
  echo "Generating binary and text examples in output/:"
  echo "  - output/DOCSIS-GOLDEN.bin"
  echo "  - output/DOCSIS-GOLDEN-roundtrip.txt"

  mkdir -p output
  java -jar oscar.jar -c -s d 3 \
    -i src/com/comcast/oscar/examples/testfiles/DOCSIS-GOLDEN.txt \
    -o output/DOCSIS-GOLDEN.bin
  java -jar oscar.jar -d -s d 3 \
    -i output/DOCSIS-GOLDEN.bin \
    > output/DOCSIS-GOLDEN-roundtrip.txt
}

case "$(uname -s 2>/dev/null || echo "")" in
  Linux)
    # Keep existing Java 21 if already available.
    if ! verify_jdk21 >/dev/null 2>&1; then
      if command -v sudo >/dev/null 2>&1 && sudo -n true 2>/dev/null; then
        "$(dirname "$0")/scripts/install-jdk21-linux.sh"
      else
        install_local_jdk21
        export JAVA_HOME="${HOME}/.local/temurin-21"
        export PATH="${JAVA_HOME}/bin:${PATH}"
      fi
      verify_jdk21
    else
      verify_jdk21
    fi
    ensure_maven
    ensure_snmptranslate
    configure_local_tool_paths

    if [ "${DEVELOPMENT_SETUP}" -eq 1 ]; then
      ensure_github_cli
      ensure_python3
      setup_python_environment
      ensure_markdownlint
      echo "For GitHub releases, authenticate once: gh auth login"
      echo "Check authentication with: gh auth status"
    fi

    if [ "${BUILD_OSCAR_JAR}" -eq 1 ]; then
      build_oscar_jar
    fi

    echo "Installation complete."
    echo "Run: source \"${HOME}/.oscar-env\""
    exit 0
    ;;
  Darwin)
    echo "macOS is not supported by this installer yet."
    echo "Install a Java 21 JDK manually."
    exit 1
    ;;
  MINGW*|MSYS*|CYGWIN*|Windows_NT)
    if command -v powershell >/dev/null 2>&1; then
      echo "Windows installer currently installs JDK 21, not JRE."
      powershell -NoProfile -ExecutionPolicy Bypass -File ".\\scripts\\install-jdk21-windows.ps1"
      verify_jdk21
      exit 0
    fi
    ;;
esac

echo "Unsupported or unknown OS."
echo "Linux: ./scripts/install-jdk21-linux.sh"
echo "Windows: powershell -NoProfile -ExecutionPolicy Bypass -File .\\scripts\\install-jdk21-windows.ps1"
exit 1
