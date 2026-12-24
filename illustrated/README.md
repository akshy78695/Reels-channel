# Illustrated 2D reels (trial)

A second way to make reels, next to the 3D one in `auto/`: detailed 2D illustrated pictures from
FLUX.2 [klein] 4B, then moving clips from Wan 2.2 TI2V-5B for the shots that need real body movement.
Both models are Apache 2.0 (free, and their outputs may be used commercially).

- `gen_images.py`: pictures. Character and room pictures ("refs") are drawn first; every shot then uses
  them as reference images so the faces, clothes and rooms match from shot to shot.
- `wan_clip.py`: 2 to 3 second moving clips from a shot picture.
- `<reel>/shots.json`: the characters, rooms and shots of one reel. `<reel>/clips.json`: which shots move.
- Workflow `Illustrated sample`: runs these on GitHub for review. It posts nothing.
