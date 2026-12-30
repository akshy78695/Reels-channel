"""Render one shot of a reel to a 30 fps clip.

usage:
  python shotrun.py <reel_dir> <shot>                 render the shot -> build/shots/shot_<shot>.mp4
  python shotrun.py <reel_dir> still <shot> <u> ...   render test stills at progress u (0..1) -> build/stills/
  GEOCHECK=1 prints geometry problems (lib/geocheck.py) at each still frame; GEOCHECK=only checks without rendering.

Shot length comes from build/timing.json (made by vo.py), so a reel's code never hard-codes seconds.

style "blender" (reel.json): the reel's shots.py defines
    build(shot, dur, fps) -> optional on_frame(f) callback
  It builds the shot's scene with the helpers in toon.py and keys the animation on frames 1..N.
style "2d": the reel's scene.py defines
    draw(shot, t, dur) -> PIL.Image (1080x1920, RGB)
Env: PCT (render size %, default 75), SAMPLES (default 8), STEP (render every Nth frame, default 2).
"""
import importlib.util, json, math, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
FPS = 30


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def encode(frames_dir, out, n_frames, step):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', f'{FPS}/{step}', '-i', f'{frames_dir}/%05d.png',
                    '-vf', f'fps={FPS},scale=1080:1920:flags=lanczos', '-frames:v', str(n_frames),
                    '-c:v', 'libx264', '-crf', '12', '-preset', 'medium', '-pix_fmt', 'yuv420p', out], check=True)


def render_blender(d, shot, dur, frames, out_frames, step):
    import bpy
    sys.path.insert(0, d)
    shots = load_module(os.path.join(d, 'shots.py'), 'reel_shots')
    n = max(1, round(dur * FPS))
    cb = shots.build(int(shot), dur, FPS)
    s = bpy.context.scene
    s.frame_start, s.frame_end = 1, n
    try:                                   # hands and forearms never go into the body, in any frame
        import armguard
        armguard.guard(1, n, log=lambda m: print(f'shot {shot}: {m}', flush=True))
    except Exception as e:
        print(f'shot {shot}: armguard skipped: {e}', flush=True)
    for i, f in enumerate(frames):
        s.frame_set(f)
        if cb:
            cb(f)
        if os.environ.get('GEOCHECK'):
            import geocheck
            for p in geocheck.check():
                print(f'GEOCHECK shot {shot} frame {f}: {p}', flush=True)
            if os.environ.get('GEOCHECK') == 'only':
                continue
        s.render.filepath = os.path.join(out_frames, f'{i:05d}.png')
        bpy.ops.render.render(write_still=True)
        print(f'shot {shot} frame {f}/{n}', flush=True)


def render_2d(d, shot, dur, frames, out_frames):
    sys.path.insert(0, d)
    sc = load_module(os.path.join(d, 'scene.py'), 'reel_scene')
    for i, f in enumerate(frames):
        im = sc.draw(int(shot), (f - 1) / FPS, dur)
        im.convert('RGB').resize((1080, 1920)).save(os.path.join(out_frames, f'{i:05d}.png'))
        if i % 60 == 0:
            print(f'shot {shot} frame {f}', flush=True)


def main():
    d = os.path.abspath(sys.argv[1])
    spec = json.load(open(os.path.join(d, 'reel.json'), encoding='utf8'))
    timing = json.load(open(os.path.join(d, 'build', 'timing.json')))
    style = spec.get('style', 'blender')
    still = sys.argv[2] == 'still'
    shot = sys.argv[3] if still else sys.argv[2]
    a, b = timing['shots'][str(shot)]
    dur = b - a
    n = max(1, round(dur * FPS))
    if still:
        us = [float(x) for x in sys.argv[4:]] or [0.5]
        frames = [max(1, min(n, 1 + round(u * (n - 1)))) for u in us]
        out_frames = os.path.join(d, 'build', 'stills', f'tmp_{shot}')
        step = 1
    else:
        step = int(os.environ.get('STEP', 2)) if style == 'blender' else 1
        frames = list(range(1, n + 1, step))
        out_frames = os.path.join(d, 'build', 'frames', str(shot))
    shutil.rmtree(out_frames, ignore_errors=True); os.makedirs(out_frames)
    if style == 'blender':
        render_blender(d, shot, dur, frames, out_frames, step)
    else:
        render_2d(d, shot, dur, frames, out_frames)
    if still and os.environ.get('GEOCHECK') == 'only':
        shutil.rmtree(out_frames, ignore_errors=True)
        return
    if still:
        for i, f in enumerate(frames):
            dst = os.path.join(d, 'build', 'stills', f'shot{shot}_f{f}.png')
            shutil.move(os.path.join(out_frames, f'{i:05d}.png'), dst); print('still', dst)
        shutil.rmtree(out_frames)
        return
    os.makedirs(os.path.join(d, 'build', 'shots'), exist_ok=True)
    out = os.path.join(d, 'build', 'shots', f'shot_{shot}.mp4')
    encode(out_frames, out, n, step)
    shutil.rmtree(out_frames)
    print('clip', out, n, 'frames')


if __name__ == '__main__':
    main()
