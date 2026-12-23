#!/bin/bash
# Trilobite OS - build one .deb per package source dir.
# Usage: bash 04-make-debs.sh ASSETS_DIR OUT_DIR [VERSION]
#   Every ASSETS_DIR/trilobite-*/ becomes OUT_DIR/<name>_<version>_all.deb.
#   Version: the dir's `version` file if present, else VERSION (default 0.1.0).
# Package dir layout (see SPEC.md):
#   rootfs/      files installed as-is (root:root)
#   control      extra control fields (Depends:, Description:, ...)
#   preinst postinst prerm postrm   optional maintainer scripts
#   conffiles    optional; without it every regular file under /etc is one
#   version      optional
# Anything else in the dir (src/, preview*.png, notes) is not packaged.
set -euo pipefail
A="${1:?usage: 04-make-debs.sh ASSETS_DIR OUT_DIR [VERSION]}"
OUT="${2:?usage: 04-make-debs.sh ASSETS_DIR OUT_DIR [VERSION]}"
DEFVER="${3:-0.1.0}"
MAINT="Trilobite OS <noreply@users.noreply.github.com>"
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
mkdir -p "$OUT"
OUT="$(cd "$OUT" && pwd)"

shopt -s nullglob
dirs=("$A"/trilobite-*/)
[ ${#dirs[@]} -gt 0 ] || { echo "no trilobite-*/ dirs in $A" >&2; exit 1; }

built=0
for src in "${dirs[@]}"; do
  src="${src%/}"; n="$(basename "$src")"
  if [ ! -f "$src/control" ]; then echo "skip $n: no control file" >&2; continue; fi
  ver="$DEFVER"
  [ -s "$src/version" ] && ver="$(tr -d ' \n\r\t' < "$src/version")"
  d="$W/$n"; rm -rf "$d"; mkdir -p "$d/DEBIAN"

  # --- payload
  if [ -d "$src/rootfs" ]; then
    # files at the top of rootfs/ (not in a dir) are a mistake: leave them out
    for f in "$src/rootfs"/* "$src/rootfs"/.[!.]*; do
      if [ -d "$f" ] && [ ! -L "$f" ]; then
        cp -a --no-preserve=ownership "$f" "$d/"
      else
        echo "  $n: ignoring rootfs/$(basename "$f") (not in a directory)" >&2
      fi
    done
  fi
  find "$d" -path "$d/DEBIAN" -prune -o \( -name '.gitkeep' -o -name '.DS_Store' -o -name '*~' \
       -o -name '*.swp' -o -name '*.orig' -o -name '*.rej' \) -print0 | xargs -0r rm -f

  # --- modes: dirs 755, files 644, executables 755
  find "$d" -path "$d/DEBIAN" -prune -o -type d -exec chmod 0755 {} +
  find "$d" -path "$d/DEBIAN" -prune -o -type f -exec chmod 0644 {} +
  for p in usr/bin usr/sbin usr/libexec usr/games etc/kernel/postinst.d etc/kernel/postrm.d \
           etc/kernel/preinst.d etc/kernel/prerm.d etc/network/if-up.d \
           etc/NetworkManager/dispatcher.d lib/live/config usr/lib/live/config; do
    [ -d "$d/$p" ] && find "$d/$p" -type f -exec chmod 0755 {} +
  done
  # helper scripts in usr/lib/<pkg>/ and anything else starting with #!
  while IFS= read -r -d '' f; do
    case "$f" in
      */etc/polkit-1/*|*/usr/share/polkit-1/*|*/usr/share/applications/*|*/etc/xdg/autostart/*) continue ;;
    esac
    if [ "$(head -c 2 "$f")" = '#!' ]; then chmod 0755 "$f"; fi
  done < <(find "$d" -path "$d/DEBIAN" -prune -o -type f -print0)
  [ -d "$d/etc/sudoers.d" ] && find "$d/etc/sudoers.d" -type f -exec chmod 0440 {} +
  [ -d "$d/etc/polkit-1/rules.d" ] && find "$d/etc/polkit-1/rules.d" -type f -exec chmod 0644 {} +

  # --- maintainer scripts + conffiles
  for s in preinst postinst prerm postrm config templates triggers; do
    if [ -f "$src/$s" ]; then
      tr -d '\r' < "$src/$s" > "$d/DEBIAN/$s"
      case "$s" in templates|triggers) chmod 0644 "$d/DEBIAN/$s" ;;
        *) chmod 0755 "$d/DEBIAN/$s"; bash -n "$d/DEBIAN/$s" ;; esac
    fi
  done
  if [ -f "$src/conffiles" ]; then
    grep -v '^[[:space:]]*$' "$src/conffiles" > "$d/DEBIAN/conffiles" || true
  elif [ -d "$d/etc" ]; then
    (cd "$d" && find etc -type f | sed 's#^#/#' | LC_ALL=C sort) > "$d/DEBIAN/conffiles"
  fi
  if [ -f "$d/DEBIAN/conffiles" ]; then
    while IFS= read -r c; do
      [ -f "$d$c" ] || { echo "$n: conffile $c is not in the package" >&2; exit 1; }
    done < "$d/DEBIAN/conffiles"
    [ -s "$d/DEBIAN/conffiles" ] || rm -f "$d/DEBIAN/conffiles"
    [ -f "$d/DEBIAN/conffiles" ] && chmod 0644 "$d/DEBIAN/conffiles"
  fi

  # --- md5sums
  (cd "$d" && find . -path ./DEBIAN -prune -o -type f -print0 | LC_ALL=C sort -z \
     | xargs -0r md5sum | sed 's#  \./#  #') > "$d/DEBIAN/md5sums"
  [ -s "$d/DEBIAN/md5sums" ] || rm -f "$d/DEBIAN/md5sums"
  [ -f "$d/DEBIAN/md5sums" ] && chmod 0644 "$d/DEBIAN/md5sums"

  # --- control
  extra="$(tr -d '\r' < "$src/control" | grep -viE '^(Package|Version|Architecture|Maintainer|Installed-Size):' || true)"
  grep -qi '^Description:' <<<"$extra" || { echo "$n: control has no Description:" >&2; exit 1; }
  size=$(du -sk --exclude=DEBIAN "$d" | cut -f1)
  {
    echo "Package: $n"
    echo "Version: $ver"
    echo "Architecture: all"
    echo "Maintainer: $MAINT"
    echo "Installed-Size: $size"
    grep -qi '^Section:' <<<"$extra" || echo "Section: misc"
    grep -qi '^Priority:' <<<"$extra" || echo "Priority: optional"
    printf '%s\n' "$extra" | sed '/^[[:space:]]*$/d'
  } > "$d/DEBIAN/control"
  chmod 0644 "$d/DEBIAN/control"

  deb="$OUT/${n}_${ver}_all.deb"
  dpkg-deb -Zxz --root-owner-group --build "$d" "$deb" >/dev/null
  echo "built $deb ($(du -k "$deb" | cut -f1) KB)"
  dpkg-deb -I "$deb" | sed -n '/^ Package:/,$p' | sed 's/^/    /'
  echo "    files: $(dpkg-deb -c "$deb" | grep -vc '/$')"
  built=$((built + 1))
done
echo "$built package(s) in $OUT"
