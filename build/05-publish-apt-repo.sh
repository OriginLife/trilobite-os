#!/bin/bash
# Trilobite OS - put the Trilobite .debs into the apt repo checkout and sign it.
# Usage: bash 05-publish-apt-repo.sh DEBS_DIR REPO_CHECKOUT GNUPGHOME
#   DEBS_DIR       dir with trilobite-*_all.deb (from 04-make-debs.sh)
#   REPO_CHECKOUT  local checkout of the trilobite-apt repo (created if missing)
#   GNUPGHOME      gpg home holding the archive signing key (secret key), or
#                  --unsigned: the key is on another computer. Then dists/stable/Release has to be
#                  signed there into InRelease and Release.gpg before the checkout is pushed:
#                    gpg --digest-algo SHA512 --clearsign -o InRelease Release
#                    gpg --digest-algo SHA512 -abs -o Release.gpg Release
# This only writes files locally. Committing and pushing the checkout (GitHub
# Pages then serves it at https://originlife.github.io/trilobite-apt/) is a
# separate, deliberate step.
set -euo pipefail
DEBS="${1:?usage: 05-publish-apt-repo.sh DEBS_DIR REPO_CHECKOUT GNUPGHOME}"
R="${2:?usage: 05-publish-apt-repo.sh DEBS_DIR REPO_CHECKOUT GNUPGHOME}"
KEYHOME="${3:?usage: 05-publish-apt-repo.sh DEBS_DIR REPO_CHECKOUT GNUPGHOME}"
PUB="$(cd "$(dirname "$0")" && pwd)/trilobite-archive-keyring.asc"
command -v apt-ftparchive >/dev/null || { echo "needs apt-ftparchive (apt-utils)" >&2; exit 1; }

SHIPPED="$(gpg --batch --show-keys --with-colons "$PUB" | awk -F: '/^fpr/{print $10; exit}')"
FPR="$SHIPPED"
if [ "$KEYHOME" != --unsigned ]; then
  export GNUPGHOME="$KEYHOME"
  FPR="$(gpg --batch --list-secret-keys --with-colons | awk -F: '/^fpr/{print $10; exit}')"
  [ -n "$FPR" ] || { echo "no secret key in $GNUPGHOME" >&2; exit 1; }
  # systems only trust the key that ships with them
  [ "$FPR" = "$SHIPPED" ] ||
    { echo "the key in $GNUPGHOME is not the one in $PUB" >&2; exit 1; }
fi

shopt -s nullglob
debs=("$DEBS"/trilobite-*_all.deb)
[ ${#debs[@]} -gt 0 ] || { echo "no trilobite-*_all.deb in $DEBS" >&2; exit 1; }

mkdir -p "$R/pool/main" "$R/dists/stable/main/binary-amd64" "$R/dists/stable/main/binary-all"
# older versions stay in the pool; apt picks the newest
# A version that is already published never changes: computers that have it would not notice. Raise its `version` instead.
for f in "${debs[@]}"; do
  n="$(basename "$f")"
  if [ -e "$R/pool/main/$n" ]; then echo "already published, kept: $n"; else cp "$f" "$R/pool/main/"; fi
done
cd "$R"

apt-ftparchive packages pool/main > dists/stable/main/binary-all/Packages
cp dists/stable/main/binary-all/Packages dists/stable/main/binary-amd64/Packages
for d in binary-all binary-amd64; do
  gzip -9nkf "dists/stable/main/$d/Packages"
  xz -9kf "dists/stable/main/$d/Packages"
done

rm -f dists/stable/Release dists/stable/InRelease dists/stable/Release.gpg
REL="$(mktemp)"; trap 'rm -f "$REL"' EXIT
apt-ftparchive \
  -o APT::FTPArchive::Release::Origin="Trilobite OS" \
  -o APT::FTPArchive::Release::Label="Trilobite OS" \
  -o APT::FTPArchive::Release::Suite=stable \
  -o APT::FTPArchive::Release::Codename=stable \
  -o APT::FTPArchive::Release::Architectures="amd64 all" \
  -o APT::FTPArchive::Release::Components=main \
  -o APT::FTPArchive::Release::Description="Trilobite OS packages" \
  release dists/stable > "$REL"
mv "$REL" dists/stable/Release
chmod 644 dists/stable/Release
if [ "$KEYHOME" = --unsigned ]; then
  echo "not signed yet: sign dists/stable/Release with the archive key before pushing"
else
  gpg --batch --yes --digest-algo SHA512 --default-key "$FPR" --clearsign -o dists/stable/InRelease dists/stable/Release
  gpg --batch --yes --digest-algo SHA512 --default-key "$FPR" -abs -o dists/stable/Release.gpg dists/stable/Release
fi
gpg --batch --yes --dearmor -o trilobite-archive-keyring.gpg "$PUB"
cp "$PUB" trilobite-archive-keyring.asc
touch .nojekyll

# package table for the landing page
rows="$(apt-ftparchive packages pool/main 2>/dev/null | awk -F': ' '
  /^Package:/ {p=$2} /^Version:/ {v=$2}
  /^$/ { if (p != "") print p " " v; p="" }
  END { if (p != "") print p " " v }' | sort -V | awk '
  { last[$1] = $2 } END { for (p in last) print p, last[p] }' | sort |
  sed 's#^\([^ ]*\) \(.*\)$#      <tr><td>\1</td><td>\2</td></tr>#')"

cat > index.html <<HTML
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Trilobite OS updates</title>
<style>
  body { margin: 0; background: #EFE6D2; color: #2F3A40; font: 16px/1.5 "DejaVu Sans", Verdana, sans-serif; }
  header { background: linear-gradient(#A9C7CF, #6E97A6); color: #fff; padding: 2.5rem 1.5rem 2rem; border-bottom: 6px solid #B89B72; }
  header h1 { margin: 0; font-size: 2rem; }
  header p { margin: .3rem 0 0; color: #EFE6D2; }
  main { max-width: 46rem; margin: 0 auto; padding: 1.5rem; }
  h2 { border-bottom: 2px solid #D8C29D; padding-bottom: .2rem; }
  pre { background: #1F272B; color: #EFE6D2; padding: 1rem; border-radius: 6px; overflow-x: auto; }
  code { font-family: "DejaVu Sans Mono", monospace; }
  table { border-collapse: collapse; width: 100%; }
  td, th { text-align: left; padding: .35rem .6rem; border-bottom: 1px solid #D8C29D; }
  th { background: #D8C29D; }
  .strata { height: 18px; background: repeating-linear-gradient(#D8C29D 0 6px, #B89B72 6px 9px, #C9B3C6 9px 11px, #D8C29D 11px 18px); }
  footer { color: #B89B72; font-size: .85rem; text-align: center; padding: 2rem 1rem; }
</style>
</head>
<body>
<header>
  <h1>Trilobite OS updates</h1>
  <p>The signed apt repository for Trilobite OS's own packages.</p>
</header>
<div class="strata"></div>
<main>
  <p>Trilobite OS already uses this repository: open <b>Update Trilobite</b> in the menu.
     To add it to another Debian 13 (trixie) system by hand:</p>
<pre><code>sudo curl -fsSLo /usr/share/keyrings/trilobite-archive-keyring.gpg \\
  https://originlife.github.io/trilobite-apt/trilobite-archive-keyring.gpg
sudo tee /etc/apt/sources.list.d/trilobite.sources &lt;&lt;'EOF'
Types: deb
URIs: https://originlife.github.io/trilobite-apt/
Suites: stable
Components: main
Signed-By: /usr/share/keyrings/trilobite-archive-keyring.gpg
EOF
sudo apt update</code></pre>
  <p>Signing key fingerprint:<br><code>${FPR}</code></p>
  <h2>Packages</h2>
  <table>
    <thead><tr><th>Package</th><th>Version</th></tr></thead>
    <tbody>
${rows}
    </tbody>
  </table>
</main>
<footer>Trilobite OS</footer>
</body>
</html>
HTML

echo "published $(find pool/main -name '*.deb' | wc -l) package file(s) in $R for key $FPR"
