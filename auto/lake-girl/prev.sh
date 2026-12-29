#!/bin/bash
cd /home/user/lk; rm -rf /home/user/prev; for s in A B C; do case $s in A) f=$(seq 1 2 77);; B) f=$(seq 79 2 137);; C) f=$(seq 139 2 240);; esac; ../v/bin/python scene.py $s 288 8 /home/user/prev $f >> ../out/prev.log 2>&1; done
