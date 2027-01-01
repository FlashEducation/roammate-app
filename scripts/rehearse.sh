#!/bin/zsh
# Build and check the site as it will be on every queued day, in throwaway copies. Fails if any build or check fails.
# scripts/rehearse.sh [keep-day keep-folder]   keeps that day's docs in the folder, to look at.
root=${0:A:h:h}; cd $root
days=(${(f)"$(date +%F; grep -oE "^ dict\(day='[0-9-]+'" scripts/later_guides.py | grep -oE '[0-9]{4}-[0-9]{2}-[0-9]{2}')"})
days=(${(ou)days}); log=$(mktemp); keep=$1; to=$2
one() {
  local c=$(mktemp -d) b k
  cp -R $root/docs $root/scripts $c/; cd $c
  sed -i '' "s/^TODAY = .*/TODAY = '$1'/" scripts/build-pages.py
  b=$(/usr/bin/python3 -B scripts/build-pages.py 2>&1 | tail -1)
  if [[ $b == *"guides written"* ]]; then
    k=$(/usr/bin/python3 -B scripts/check-pages.py 2>&1 | tail -3 | tr '\n' ' ')
    [[ $k == *", 0 problems"* ]] && echo "ok $1 $b" || echo "BAD $1 $k"
    [[ $1 == $keep ]] && rsync -a docs/ $to/
  else echo "BAD $1 build: $b"; fi
  cd /; rm -rf $c
}
n=8; for i in {1..$n}; do (for ((j=i; j<=$#days; j+=n)); do one $days[j]; done) & done >> $log; wait
grep BAD $log | sort; echo "$(grep -c '^ok' $log) of $#days days fine"; ! grep -q BAD $log
