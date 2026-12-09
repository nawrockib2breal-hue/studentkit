#!/bin/sh
# Buduje stronę z src/ i kopiuje do katalogu głównego repo (GitHub Pages)
set -e
cd "$(dirname "$0")"
python3 build.py
cd ..
find . -mindepth 1 -maxdepth 1 ! -name .git ! -name src ! -name 'google*.html' -exec rm -rf {} +
cp -r src/dist/. .
rm -rf src/dist
