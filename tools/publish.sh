#!/bin/bash
# Публикует текущую версию игры: ./tools/publish.sh "Что изменилось"
# Локальные коммиты остаются на компьютере. На GitHub уходит снимок файлов одним коммитом
# от имени Bekush23 со скрытой почтой, поверх прошлого снимка. Без force push.
set -euo pipefail
cd "$(dirname "$0")/.."
msg="${1:-Обновление игры}"
[ "$(git branch --show-current)" = main ] || { echo "Перейди в ветку main"; exit 1; }
python3 build.py
log=$(node --test test/*.test.js 2>&1) || { echo "$log"; echo "Проверки не прошли, ничего не отправлено"; exit 1; }
git add -A
git diff --cached --quiet || git commit -q -m "$msg"
parent=()
if [ -n "$(git ls-remote origin refs/heads/main)" ]; then
  git fetch -q origin main
  [ "$(git rev-parse HEAD^{tree})" != "$(git rev-parse origin/main^{tree})" ] || { echo "На сайте уже эта версия"; exit 0; }
  parent=(-p origin/main)
fi
export GIT_AUTHOR_NAME=Bekush23 GIT_COMMITTER_NAME=Bekush23
export GIT_AUTHOR_EMAIL=373251764+Bekush23@users.noreply.github.com
export GIT_COMMITTER_EMAIL=$GIT_AUTHOR_EMAIL
snap=$(git commit-tree "HEAD^{tree}" ${parent[@]+"${parent[@]}"} -m "$msg")
git -c credential.helper= -c credential.helper='!gh auth git-credential' push origin "$snap:refs/heads/main"
echo "Отправлено. Сайт обновится за пару минут: https://bekush23.github.io/ace-dnya/"
