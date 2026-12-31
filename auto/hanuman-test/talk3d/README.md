# Hanuman's talking scene, ready for the video model
Rough 3D with real acting (talk3d.py; needs the other files of film-shot; pose.py, walk.py and dress.py here are newer). 125 pictures at 16 a second, scene time 3.3 to 11.1 s, same sound as the Dec 30 test.
jobs/talk1..3: control.mp4 (distance pictures with a clearer mouth), face.png (reference with face fur and white thread), place.png, job.json. Run in order with ../move/vace.py; before job 2 and 3 copy the last 5 finished pictures of the job before into known/0000.png..0004.png.
NOT to be run on GitHub Actions. Meant for the user's own PC, after their yes.
Before running: make hips, chest and shoulders act about 1.5 times bigger; he stands too still at 6.5-7.2 s and after 9.7 s.
