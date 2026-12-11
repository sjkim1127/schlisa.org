#!/usr/bin/env bash
# forensics 프로필: 패킷/디스크/메모리/이미지/문서/스테가노
set -uo pipefail
. "$(dirname "$0")/../lib.sh"
log "forensics 프로필"

apt_install tshark tcpdump sleuthkit foremost testdisk scalpel unrar p7zip-full \
  libimage-exiftool-perl pngcheck imagemagick ffmpeg sox steghide stegseek yara \
  poppler-utils qpdf pcapfix zbar-tools tesseract-ocr gddrescue ewf-tools \
  hashcat john binwalk upx-ucl bulk-extractor libevtx-utils \
  libparse-win32registry-perl

pip_pkgs volatility3 pydicom dissect oletools scapy pyshark numpy scipy \
  opencv-python-headless pillow matplotlib python-registry python-evtx pytsk3 \
  capstone

# PNG/BMP LSB 스테가노 (시스템 gem 은 권한 문제로 실패 → user-install 후 $BIN 에 링크)
if command -v gem >/dev/null 2>&1; then
  if gem install --no-document --user-install zsteg >>/tmp/gem.log 2>&1; then
    gem_bin="$(ruby -e 'print Gem.user_dir' 2>/dev/null)/bin"
    [ -x "$gem_bin/zsteg" ] && ln -sf "$gem_bin/zsteg" "$BIN/zsteg"
  else
    warn "zsteg 설치 실패"
    tail -3 /tmp/gem.log | sed 's/^/    /' >&2
  fi
else
  warn "ruby/gem 없음 — zsteg 생략"
fi

# Windows 레지스트리 분석 (RegRipper)
if clone_tool https://github.com/keydet89/RegRipper3.0 RegRipper3.0; then
  cat > "$BIN/rip" <<EOF
#!/usr/bin/env bash
exec perl "$TOOLS/RegRipper3.0/rip.pl" "\$@"
EOF
  chmod +x "$BIN/rip"
fi

for c in tshark fls icat exiftool steghide zsteg pngcheck 7z unrar hashcat john rip; do
  need "$c" && echo "  ok   $c" || warn "$c 없음"
done
for c in bulk_extractor evtxexport; do
  need "$c" && echo "  ok   $c" || warn "$c 없음"
done
python3 -c "import volatility3, pydicom, oletools; print('  ok   volatility3/pydicom/oletools')" \
  || warn "forensics import 실패"
