# From rough 3D to the finished film shot (what worked, Dec 31)
1. `../film-shot`: rough 3D shot, its distance maps (depth) and head positions (proj.py).
2. `../keys`: design sheet, empty camp and key pictures, made from rough frames with FLUX.2 klein 4B.
3. `../move`: Wan 2.1 VACE 14B (Q4_K_S, 4 fast steps, 384x672, 45 pictures a piece) on a free GitHub machine, 1 h 10 min to 2 h 10 min a piece.
   - `shot14b` = closing half (depth + face + camp pictures). `open14c` = opening half, its last 5 pictures fixed to the closing half so they join.
   - Only machines with fast half precision are worth using (`fast_only`).
   - vace.py must drop the reference pictures from the start of the result (fixed after shot14b).
   - Small model (1.3B, self-forcing dmd, 6 steps, 38 min) is a good quick preview: shot13d.
4. Here: clean.py (paints out a green speck), headfix.py (steadies his small face using the 3D head position), moon.py (removes a second moon), finish.sh (enlarge to 1080x1920, 32 a second).
Not tested yet: talking, two characters, touching. Nothing posted.
