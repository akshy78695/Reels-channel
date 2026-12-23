#!/bin/bash
# Wan 2.2 image-to-video test (Aruna, the half-born charioteer of the Sun), for a rented RTX 4090 with 24 GB.
# Safe to run again: it skips what is already done.
cd "$(dirname "$0")"
K="$(pwd)"
say()  { echo "[$(date +%H:%M:%S)] $*"; }
fail() { say "STOPPED: $*"; exit 1; }
COMMIT=0044fea85e9e7d1bfadddbcae4140d52c21fbdcc
export PIP_BREAK_SYSTEM_PACKAGES=1 PIP_ROOT_USER_ACTION=ignore

# ---------- 1. graphics card and Python with PyTorch ----------
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader || fail "no NVIDIA graphics card found"
PY=""
for p in python /venv/main/bin/python python3 /opt/conda/bin/python; do
  if command -v "$p" >/dev/null 2>&1 && "$p" -c "import torch,sys; sys.exit(0 if torch.cuda.is_available() else 1)" >/dev/null 2>&1; then PY="$p"; break; fi
done
if [ -z "$PY" ]; then
  say "PyTorch not found, installing it (a few minutes)"
  python3 -m venv "$K/venv" || fail "could not make a Python environment"
  PY="$K/venv/bin/python"
  "$PY" -m pip install -q torch torchvision torchaudio > torch.log 2>&1 || fail "PyTorch install, see torch.log"
fi
say "Using $PY ($("$PY" -c 'import torch;print("torch",torch.__version__)'))"

# ---------- 2. ComfyUI ----------
if [ ! -f ComfyUI/main.py ]; then
  say "Getting ComfyUI"
  rm -rf ComfyUI_dl && mkdir ComfyUI_dl && cd ComfyUI_dl && git init -q && \
    git remote add origin https://github.com/comfyanonymous/ComfyUI && \
    git fetch -q --depth 1 origin $COMMIT && git checkout -q FETCH_HEAD && cd "$K" || fail "could not download ComfyUI"
  rm -rf ComfyUI && mv ComfyUI_dl ComfyUI
fi
if [ ! -f ComfyUI/.deps_ok ]; then
  say "Installing ComfyUI parts (a few minutes)"
  "$PY" -m pip install -q -r ComfyUI/requirements.txt > deps.log 2>&1 || fail "ComfyUI install, see deps.log"
  "$PY" -c "import torch; assert torch.cuda.is_available()" || fail "PyTorch lost the graphics card after install, see deps.log"
  touch ComfyUI/.deps_ok
fi

# ---------- 3. Wan 2.2 model files (about 35 GB) ----------
R22=https://huggingface.co/Comfy-Org/Wan_2.2_ComfyUI_Repackaged/resolve/main/split_files
R21=https://huggingface.co/Comfy-Org/Wan_2.1_ComfyUI_repackaged/resolve/main/split_files
get() { # folder url min_bytes
  local f="ComfyUI/models/$1/$(basename "$2")"
  mkdir -p "ComfyUI/models/$1"
  if [ -f "$f" ] && [ "$(stat -c %s "$f")" -ge "$3" ]; then return 0; fi
  say "Downloading $(basename "$2")"
  for try in 1 2 3; do
    curl -fL --retry 5 --retry-delay 5 -C - -o "$f" "$2" -s -S && [ "$(stat -c %s "$f")" -ge "$3" ] && return 0
    say "  retrying ($try)"; sleep 5
  done
  fail "download of $(basename "$2") did not finish"
}
get diffusion_models $R22/diffusion_models/wan2.2_i2v_high_noise_14B_fp8_scaled.safetensors 13000000000
get diffusion_models $R22/diffusion_models/wan2.2_i2v_low_noise_14B_fp8_scaled.safetensors 13000000000
get loras $R22/loras/wan2.2_i2v_lightx2v_4steps_lora_v1_high_noise.safetensors 1000000000
get loras $R22/loras/wan2.2_i2v_lightx2v_4steps_lora_v1_low_noise.safetensors 1000000000
get text_encoders $R21/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors 6000000000
get vae $R22/vae/wan_2.1_vae.safetensors 200000000
say "All model files ready"

# ---------- 4. start ComfyUI and make the 4 clips ----------
if ! curl -s 127.0.0.1:8188/api/system_stats >/dev/null; then
  say "Starting ComfyUI"
  (cd ComfyUI && nohup "$PY" main.py --listen 127.0.0.1 --port 8188 > "$K/comfy.log" 2>&1 &)
  for i in $(seq 1 120); do sleep 3; curl -s 127.0.0.1:8188/api/system_stats >/dev/null && break; done
  curl -s 127.0.0.1:8188/api/system_stats >/dev/null || { tail -20 comfy.log; fail "ComfyUI did not start, see comfy.log"; }
fi
mkdir -p ComfyUI/input
say "Making 4 clips of 5 seconds (about 2 to 4 minutes each, the first is slower)"
"$PY" make_clips.py || { tail -20 comfy.log; fail "clip making stopped, see comfy.log (type: bash go.sh  to carry on)"; }

cd out && rm -f aruna_clips.zip && "$PY" -c "import zipfile,glob;z=zipfile.ZipFile('aruna_clips.zip','w');[z.write(f) for f in sorted(glob.glob('shot*.mp4'))];z.close()"
say "DONE. Download wan_kit/out/aruna_clips.zip ($(du -h aruna_clips.zip | cut -f1)), send it to me, then delete the machine on Vast.ai."
