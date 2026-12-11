#!/usr/bin/env bash
# forensics 프로필: 패킷/디스크/메모리/이미지/문서/스테가노
set -uo pipefail
. "$(dirname "$0")/../lib.sh"
log "forensics 프로필"

apt_install tshark tcpdump sleuthkit foremost testdisk scalpel unrar p7zip-full \
  libimage-exiftool-perl pngcheck imagemagick ffmpeg sox steghide stegseek yara \
  poppler-utils qpdf pcapfix zbar-tools tesseract-ocr gddrescue ewf-tools \
  hashcat john binwalk upx-ucl

pip_install volatility3 pydicom dissect oletools scapy pyshark numpy scipy \
  opencv-python-headless pillow matplotlib python-registry python-evtx pytsk3 \
  capstone

# PNG/BMP LSB 스테가노
gem install --no-document zsteg >/dev/null 2>&1 || warn "zsteg 설치 실패"

for c in tshark fls icat exiftool steghide zsteg pngcheck 7z unrar hashcat john; do
  need "$c" && echo "  ok   $c" || warn "$c 없음"
done
python3 -c "import volatility3, pydicom, oletools; print('  ok   volatility3/pydicom/oletools')" 2>/dev/null || true
