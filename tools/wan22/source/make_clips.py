# Sends the 4 shots to the local ComfyUI (Wan 2.2 image-to-video, 14B fp8 + 4-step LoRA)
# and copies the finished clips to ./out. Usage: python3 make_clips.py [--only 2]
import json, os, shutil, sys, time, urllib.request, urllib.error

URL = "http://127.0.0.1:8188/api"
HERE = os.path.dirname(os.path.abspath(__file__))
COMFY = os.path.join(HERE, "ComfyUI")
OUT = os.path.join(HERE, "out")
W, H, FRAMES = 544, 960, 81  # 81 frames = 5 s at 16 fps

NEG = ("过曝，静态，细节模糊不清，字幕，整体发灰，最差质量，低质量，JPEG压缩残留，丑陋的，残缺的，多余的手指，"
       "画得不好的手部，画得不好的脸部，畸形的，毁容的，形态畸形的肢体，手指融合，静止不动的画面，杂乱的背景，三条腿，"
       "背景人很多，倒着走, extra people, text, watermark")
STYLE = " Hand-painted Indian mythology illustration style, keep the painting style, smooth natural motion."
SHOTS = [
    ("shot1", "shot1.jpg", 101,
     "Hanuman ji slowly opens his eyes wider and looks into the camera with calm devotion, fine orange sindoor powder "
     "drifts and sparkles in the air in front of him, the oil lamp flames flicker, a soft golden divine glow pulses "
     "behind his crown, slow camera push in."),
    ("shot2", "shot2.jpg", 202,
     "Mata Sita gently draws red sindoor along her hair parting with her fingertip and lowers her hand, her bangles and "
     "earrings move; behind her Hanuman ji tilts his head with curiosity and blinks; the hanging oil lamps sway, dust "
     "floats in the warm sunbeams, slow camera push in."),
    ("shot3", "shot3.jpg", 303,
     "Mata Sita smiles warmly and speaks, her lips moving naturally, she touches the sindoor in her hair parting, her "
     "earrings sway, Hanuman ji's folded hands at the edge of the frame, warm lamp light flickers, subtle slow camera move."),
    ("shot4", "shot4.jpg", 404,
     "Hanuman ji tips the big brass pot and bright orange sindoor powder pours over his head and body, a huge orange "
     "powder cloud bursts and swirls around him in the wind, marigold garlands sway, he laughs with joy, the camera "
     "slowly pulls back."),
]

def graph(prefix, image, seed, text):
    hi, lo = "wan2.2_i2v_high_noise_14B_fp8_scaled.safetensors", "wan2.2_i2v_low_noise_14B_fp8_scaled.safetensors"
    return {
        "1": {"class_type": "CLIPLoader", "inputs": {"clip_name": "umt5_xxl_fp8_e4m3fn_scaled.safetensors", "type": "wan", "device": "default"}},
        "2": {"class_type": "VAELoader", "inputs": {"vae_name": "wan_2.1_vae.safetensors"}},
        "3": {"class_type": "UNETLoader", "inputs": {"unet_name": hi, "weight_dtype": "default"}},
        "4": {"class_type": "UNETLoader", "inputs": {"unet_name": lo, "weight_dtype": "default"}},
        "5": {"class_type": "LoraLoaderModelOnly", "inputs": {"model": ["3", 0], "lora_name": "wan2.2_i2v_lightx2v_4steps_lora_v1_high_noise.safetensors", "strength_model": 1.0}},
        "6": {"class_type": "LoraLoaderModelOnly", "inputs": {"model": ["4", 0], "lora_name": "wan2.2_i2v_lightx2v_4steps_lora_v1_low_noise.safetensors", "strength_model": 1.0}},
        "7": {"class_type": "ModelSamplingSD3", "inputs": {"model": ["5", 0], "shift": 5.0}},
        "8": {"class_type": "ModelSamplingSD3", "inputs": {"model": ["6", 0], "shift": 5.0}},
        "9": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["1", 0], "text": text + STYLE}},
        "10": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["1", 0], "text": NEG}},
        "11": {"class_type": "LoadImage", "inputs": {"image": image}},
        "12": {"class_type": "WanImageToVideo", "inputs": {"positive": ["9", 0], "negative": ["10", 0], "vae": ["2", 0],
                                                         "start_image": ["11", 0], "width": W, "height": H, "length": FRAMES, "batch_size": 1}},
        "13": {"class_type": "KSamplerAdvanced", "inputs": {"model": ["7", 0], "add_noise": "enable", "noise_seed": seed, "steps": 4, "cfg": 1.0,
                                                          "sampler_name": "euler", "scheduler": "simple", "positive": ["12", 0], "negative": ["12", 1],
                                                          "latent_image": ["12", 2], "start_at_step": 0, "end_at_step": 2, "return_with_leftover_noise": "enable"}},
        "14": {"class_type": "KSamplerAdvanced", "inputs": {"model": ["8", 0], "add_noise": "disable", "noise_seed": 0, "steps": 4, "cfg": 1.0,
                                                          "sampler_name": "euler", "scheduler": "simple", "positive": ["12", 0], "negative": ["12", 1],
                                                          "latent_image": ["13", 0], "start_at_step": 2, "end_at_step": 10000, "return_with_leftover_noise": "disable"}},
        "15": {"class_type": "VAEDecode", "inputs": {"samples": ["14", 0], "vae": ["2", 0]}},
        "16": {"class_type": "CreateVideo", "inputs": {"images": ["15", 0], "fps": 16.0}},
        "17": {"class_type": "SaveVideo", "inputs": {"video": ["16", 0], "filename_prefix": "wan/" + prefix, "format": "mp4", "codec": "h264"}},
    }

def call(path, data=None):
    req = urllib.request.Request(URL + path, data=json.dumps(data).encode() if data is not None else None,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        print("ComfyUI said:", e.read().decode()[:3000]); raise

def main():
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    dry = "--check" in sys.argv  # only send, don't wait (for testing the graph)
    os.makedirs(OUT, exist_ok=True)
    for prefix, image, seed, text in SHOTS:
        if only and prefix != "shot" + only: continue
        final = os.path.join(OUT, prefix + ".mp4")
        if os.path.exists(final) and not only:
            print(prefix, "already done"); continue
        shutil.copy(os.path.join(HERE, "images", image), os.path.join(COMFY, "input", image))
        r = call("/prompt", {"prompt": graph(prefix, image, seed, text)})
        if r.get("node_errors"): print("Graph problem:", r["node_errors"]); sys.exit(1)
        pid = r["prompt_id"]; print(prefix, "sent", pid, flush=True)
        if dry: continue
        t0 = time.time()
        while True:
            time.sleep(10)
            h = call("/history/" + pid).get(pid)
            if not h: continue
            st = h.get("status", {})
            if st.get("status_str") == "error":
                print(prefix, "FAILED:", json.dumps(st.get("messages", []))[-1500:]); sys.exit(1)
            if st.get("completed"):
                vids = [v for o in h.get("outputs", {}).values() for k in ("images", "videos", "gifs") for v in o.get(k, [])]
                if not vids: print(prefix, "finished but no video found:", h.get("outputs")); sys.exit(1)
                v = vids[0]
                src = os.path.join(COMFY, "output", v.get("subfolder", ""), v["filename"])
                shutil.copy(src, final)
                print(prefix, "done in %d s" % (time.time() - t0), flush=True)
                break

if __name__ == "__main__":
    main()
