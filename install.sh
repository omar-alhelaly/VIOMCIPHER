#!/usr/bin/env bash
#
# VIOMCIPHER installer for Kali Linux (and any Linux with python3)
# Made by Zeckor & Vida - https://www.linkedin.com/in/omar-abdulaziz-a092b8373
#
set -euo pipefail

SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

RED='\033[92m'
BOLD='\033[1m'
GREY='\033[90m'
RESET='\033[0m'

echo -e "${RED}${BOLD}"
printf '%s\n' ' _    __________  __  _________________  __  ____________' '| |  / /  _/ __ \/  |/  / ____/  _/ __ \/ / / / ____/ __ \' '| | / // // / / / /|_/ / /    / // /_/ / /_/ / __/ / /_/ /' '| |/ // // /_/ / /  / / /____/ // ____/ __  / /___/ _, _/' '|___/___/\____/_/  /_/\____/___/_/   /_/ /_/_____/_/ |_|'
echo -e "${RESET}"
echo -e "${GREY}VIOMCIPHER installer${RESET}"
echo
# Credit block: version and authors on one line, then one author per line.
# The version is read from the source so it cannot drift from the tool's.
VER="$(sed -n 's/^VERSION = "\([^"]*\)"/\1/p' "$SRC_DIR/viomcipher.py" | head -n1)"
echo -e "${GREY}VIOMCIPHER v${VER} · Made by Zeckor & Vida${RESET}"
echo -e "${GREY}Zeckor: linkedin.com/in/omar-abdulaziz-a092b8373${RESET}"
echo -e "${GREY}Vida: linkedin.com/in/abdallah-saed-86a42936a${RESET}"
echo

# 1. python3 check
if ! command -v python3 >/dev/null 2>&1; then
    echo -e "${RED}[!] python3 not found.${RESET} Install it first:"
    echo "    sudo apt update && sudo apt install -y python3"
    exit 1
fi
echo -e "${GREY}[+] python3 found: $(python3 --version)${RESET}"

# 2. pick install location
SUDO=""
if [[ "${1:-}" == "--user" ]]; then
    DEST="${HOME}/.local/bin"
    mkdir -p "$DEST"
    echo -e "${GREY}[+] user install into ${DEST}${RESET}"
    case ":$PATH:" in
        *":$DEST:"*) ;;
        *) echo -e "${RED}[!] ${DEST} is not in your PATH.${RESET} Add it:"
           echo "    echo 'export PATH=\"\$HOME/.local/bin:\$PATH\"' >> ~/.bashrc && source ~/.bashrc" ;;
    esac
else
    DEST="/usr/local/bin"
    if [[ ! -w "$DEST" ]]; then
        echo -e "${GREY}[+] installing system-wide (sudo) into ${DEST}${RESET}"
        SUDO="sudo"
    else
        SUDO=""
    fi
fi

# 3. install
$SUDO cp "$SRC_DIR/viomcipher.py" "$DEST/viomcipher"
$SUDO chmod +x "$DEST/viomcipher"
echo -e "${GREY}[+] installed ${DEST}/viomcipher${RESET}"

# 3b. steganography module (viomcipher steg ...)
if [[ -f "$SRC_DIR/steg.py" ]]; then
    $SUDO cp "$SRC_DIR/steg.py" "$DEST/steg.py"
    echo -e "${GREY}[+] installed ${DEST}/steg.py${RESET}"
else
    echo -e "${RED}[!] steg.py not found next to viomcipher.py${RESET}"
    echo -e "${RED}    \`viomcipher steg\` will not work without it${RESET}"
fi

# 4. verify
if "$DEST/viomcipher" --version >/dev/null 2>&1; then
    echo -e "${GREY}[+] sanity check passed:${RESET} $("$DEST/viomcipher" --version | head -n1)"
else
    echo -e "${RED}[!] sanity check failed${RESET}"
    exit 1
fi

# 5. self test against official vectors
if "$DEST/viomcipher" test --no-color >/dev/null 2>&1; then
    echo -e "${GREY}[+] known-answer tests passed (FIPS/NIST/RFC vectors)${RESET}"
else
    echo -e "${RED}[!] self test failed${RESET}"
    exit 1
fi

echo
echo -e "${GREY}Run:${RESET} viomcipher        ${GREY}(interactive wizard)${RESET}"
echo -e "${GREY} or:${RESET} viomcipher --help"
