# look.sh OUT COLS FRACS [shots]  -> quick picture sheet
cd /home/user/ts; rm -rf /home/user/out/$1; FD=${FD:-.3} python3 scene1.py ${W:-270} ${S:-8} /home/user/out/$1 $(python3 mids.py $3 $4) 2>&1 | grep -E "Error|error:|File \"/home" | head; python3 grid.py /home/user/out/$1 /home/user/out/$1.png $2 ${W:-270}
