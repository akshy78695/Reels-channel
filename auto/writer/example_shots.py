"""Example shots.py built only from lib/sets.py (copy this approach, not its story).
Story: Rohan (young) tells Papa (father) he has rented a 1RK; Papa doesn't believe the rent; they go and see it."""
from sets import *


def build(shot, dur, fps):
    n = max(2, round(dur * fps))
    F = lambda u: max(1, min(n, 1 + round(u * (n - 1))))          # frame at a share of the shot

    if shot == 1:        # hook: Papa on the sofa, phone up, shocked; Rohan in the doorway
        S = living_room(time='evening', seed=1)
        papa = S.cast('father', 'papa')
        rohan = S.cast('young', 'rohan')
        S.sit(papa, 'sofa_l', 1, n)
        S.phone(papa, F(0.1), n)
        S.stand(rohan, 'door'); S.talk(rohan, 1, n, seed=1)
        S.look(papa, F(0.3), F(0.5), rohan)
        S.camera(n, 'close', papa, push=0.08)                  # the hook: Papa's reaction, waist-up

    elif shot == 2:      # close on Papa's face as he hears the rent
        S = living_room(time='evening', seed=1)
        papa = S.cast('father', 'papa')
        S.sit(papa, 'sofa_l', 1, n, talk=True)
        S.camera(n, 'face', papa, push=0.1)                    # reaction, chest-up

    elif shot == 3:      # Rohan walks to the middle of the room and explains
        S = living_room(time='evening', seed=1)
        papa = S.cast('father', 'papa'); rohan = S.cast('young', 'rohan')
        S.sit(papa, 'sofa_l', 1, n)
        S.stand(rohan, 'door'); S.walk(rohan, 1, F(0.5), 'centre'); S.talk(rohan, F(0.5), n, seed=2)
        S.look(papa, 1, F(0.4), rohan)
        S.camera(n, 'over', papa, rohan)                       # Rohan speaks: over Papa's shoulder onto him

    elif shot == 4:      # the empty 1RK: Rohan alone in the bedroom set, by the window
        S = bedroom(time='day', seed=2)
        rohan = S.cast('young', 'rohan')
        S.stand(rohan, 'window'); S.idle(rohan, 1, n)
        S.put('cardboard_box_01', (0.4, 1.6), rot=20)          # a moving box on the floor
        S.camera(n, 'wide', rohan)                             # a new place: open on a wide shot

    elif shot == 5:      # on the street outside, Papa looks up at the building
        S = street(time='evening')
        papa = S.cast('father', 'papa'); rohan = S.cast('young', 'rohan')
        S.stand(papa, 'pavement'); S.idle(papa, 1, n)
        S.stand(rohan, 'pavement_r'); S.talk(rohan, 1, n)
        S.look(papa, 1, F(0.3), (-6.0, 1.0, 12.0))             # up at a balcony
        S.camera(n, 'two', papa, rohan)                        # both act together
    return None
