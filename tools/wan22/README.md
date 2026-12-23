# Wan 2.2 image-to-video test (Aruna, the half-born charioteer of the Sun)

`aruna_wan22_test.sh` is one self-contained file: it unpacks `source/` (go.sh, make_clips.py, 4 pictures),
installs ComfyUI (pinned commit 0044fea), downloads the Wan 2.2 14B image-to-video fp8 models + 4-step
lightx2v LoRAs (~35 GB from Comfy-Org on Hugging Face) and makes 4 clips of 5 s at 544x960, 16 fps.
Result: `wan_kit/out/aruna_clips.zip`. Needs an RTX 4090 (24 GB), 32 GB+ RAM, 80 GB disk.

On a Vast.ai machine (PyTorch template, Jupyter terminal):

    curl -fsSL https://raw.githubusercontent.com/akshy78695/Reels-channel/wan22-test/tools/wan22/aruna_wan22_test.sh -o run.sh && bash run.sh
