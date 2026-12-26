"""Download the speech-recognition, vocal-separation and photo-upscaling models (~770 MB) into models/."""
import os, subprocess, tarfile, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); M = os.path.join(ROOT, "models"); os.makedirs(M, exist_ok=True)
BASE = "https://github.com/k2-fsa/sherpa-onnx/releases/download/"
for rel, name in [("asr-models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8.tar.bz2", "sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8"),
                  ("source-separation-models/sherpa-onnx-spleeter-2stems-fp16.tar.bz2", "sherpa-onnx-spleeter-2stems-fp16")]:
    if os.path.isdir(os.path.join(M, name)): print("have", name); continue
    tgz = os.path.join(M, os.path.basename(rel)); print("downloading", name)
    urllib.request.urlretrieve(BASE + rel, tgz)
    with tarfile.open(tgz) as t: t.extractall(M)
    os.remove(tgz)
# Real-ESRGAN x4plus for tools/upscale.py (AI photo plates -> 4K); only the two model files are kept
RE = os.path.join(M, "realesrgan-ncnn")
if os.path.exists(os.path.join(RE, "realesrgan-x4plus.bin")): print("have realesrgan-ncnn")
else:
    import zipfile
    import tempfile
    os.makedirs(RE, exist_ok=True); z = os.path.join(tempfile.gettempdir(), "realesrgan.zip"); print("downloading realesrgan-ncnn")
    urllib.request.urlretrieve("https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesrgan-ncnn-vulkan-20220424-ubuntu.zip", z)
    with zipfile.ZipFile(z) as f:
        for n in f.namelist():
            if n.endswith(("realesrgan-x4plus.param", "realesrgan-x4plus.bin")):
                open(os.path.join(RE, os.path.basename(n)), "wb").write(f.read(n))
    os.remove(z)
print("models ready")
