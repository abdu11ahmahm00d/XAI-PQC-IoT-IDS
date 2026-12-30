#!/bin/bash
# Checks that a published Zenodo DOI resolves and that its zip is exactly the commit tagged v1.0.
# usage: bash verify_release.sh 10.5281/zenodo.NUMBER COMMIT     (needs git, curl, unzip, python3)
# offline test: ZIP=file.zip bash verify_release.sh 10.5281/zenodo.0 COMMIT
set -euo pipefail; DOI=$1; C=$2; U=${REPO:-https://github.com/Munkasiiiiir/XAI-PQC-IoT-IDS}; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
if [ -z "${ZIP:-}" ]; then
  L=$(curl -fsSL -o /dev/null -w '%{url_effective}' "https://doi.org/$DOI") || { echo "FAIL: the DOI does not resolve"; exit 1; }; echo "DOI resolves to $L"
  curl -fsSL "https://zenodo.org/api/records/${DOI##*.}" > "$T/r.json"
  F=$(python3 -c "import json,sys; f=json.load(open(sys.argv[1]))['files']; z=[x for x in f if x['key'].endswith('.zip')]; assert len(z)==1,'expected one zip'; print(z[0]['links']['self'])" "$T/r.json")
  curl -fsSL "$F" -o "$T/a.zip"; ZIP=$T/a.zip
  G=$(git ls-remote "$U" 'refs/tags/v1.0' 'refs/tags/v1.0^{}' | tail -1 | cut -f1); [ "$G" = "$C" ] || { echo "FAIL: tag v1.0 is '$G', not $C"; exit 1; }; echo "tag v1.0 is the cited commit"
fi
git init -q --bare "$T/g"; git -C "$T/g" fetch -q --depth 1 "$U" "$C"; W=$(git -C "$T/g" rev-parse "$C^{tree}")
mkdir "$T/x"; unzip -q "$ZIP" -d "$T/x"; cd "$T/x"; N=$(ls -A | wc -l); [ "$N" = 1 ] && cd "$(ls -A)"
git init -q .; git -c core.autocrlf=false -c filter.lfs.clean=cat -c filter.lfs.process= -c filter.lfs.required=false add -A -f .; H=$(git write-tree)
[ "$H" = "$W" ] && echo "OK: the archived zip is exactly commit $C" || { echo "FAIL: the zip differs from the commit"; exit 1; }
