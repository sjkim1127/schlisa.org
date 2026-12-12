#!/bin/sh
cd "$(dirname "$0")" || exit 1
[ -d files/frames ] || (cd files && unzip -q -o noisy_archive.zip)
sh ../noise-archive-a-derived-frames/verify.sh
python3 solve.py
sort regions.txt | awk '{print $2}' | uniq -c
