#!/bin/sh
cd "$(dirname "$0")"
python3 solve.py && python3 decrypt.py LATENT-VECTOR-COSINE
