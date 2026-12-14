#!/usr/bin/env bash
# csdeal185.github.io 배포 스크립트
#
#   bash push.sh "add: 상품명"
#
# GITHUB_PAT 환경변수(금고 secret `GITHUB_PAT`)가 필요합니다.
# work 환경의 github.com 프록시는 연결 계정(edpm1284-alt) 자격증명을 덮어쓰기 때문에
# 이 저장소에 한해 프록시를 끄고(csdeal185 토큰으로 직접 인증) 푸시한다.
set -euo pipefail
cd "$(dirname "$0")"

MSG="${1:-update site}"

python3 build.py

git add -A
if git diff --cached --quiet; then
  echo "변경 없음 — 푸시 생략"
  exit 0
fi
git commit -m "$MSG"

git -c "http.https://github.com/.proxy=" \
    -c credential.helper= \
    -c credential.helper='!f() { echo username=x-access-token; echo "password=${GITHUB_PAT}"; }; f' \
    push origin main
