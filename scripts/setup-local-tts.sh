#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."

python_bin=$(command -v python3) || { echo 'Python 3 is required.' >&2; exit 1; }
uv_bin=$(command -v uv) || { echo 'uv is required for the isolated TTS dependencies.' >&2; exit 1; }
export UV_CACHE_DIR="$PWD/.tools/local-tts/uv-cache"
root="$PWD/.tools/local-tts"
packages="$root/site-packages"
voices="$root/voices"
for path in "$PWD/.tools" "$root" "$packages" "$voices"; do
    [[ ! -L "$path" ]] || { echo "Refusing symlinked TTS path: $path" >&2; exit 1; }
done
mkdir -p -- "$packages" "$voices"

if [[ -e "$voices/en_US-ljspeech-medium.onnx" || -e "$voices/en_US-ljspeech-medium.onnx.json" || -e "$voices/MODEL_CARD" ]]; then
    [[ -f "$voices/en_US-ljspeech-medium.onnx" && -f "$voices/en_US-ljspeech-medium.onnx.json" && -f "$voices/MODEL_CARD" ]] || {
        echo "A partial voice installation exists; inspect it before continuing: $voices" >&2; exit 1;
    }
    printf '%s  %s\n' 6f52a751e2349abe7a76735eb09dc1875298c77ea2342ffd2fef79ff81b87f22 \
        "$voices/en_US-ljspeech-medium.onnx" | sha256sum -c -
    printf '%s  %s\n' 0668112b8b3ac5bb4b12c2b1a366776a \
        "$voices/en_US-ljspeech-medium.onnx.json" | md5sum -c -
    grep -Fq 'License: public domain' "$voices/MODEL_CARD"
    grep -Fq 'Trained from scratch' "$voices/MODEL_CARD"
else
    staging=$(mktemp -d "$root/.download.XXXXXXXX")
    trap 'rm -rf -- "$staging"' EXIT
    base='https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/ljspeech/medium'
    curl --fail --silent --show-error --location --connect-timeout 10 --max-time 300 --proto '=https' --proto-redir '=https' \
        "$base/en_US-ljspeech-medium.onnx" -o "$staging/en_US-ljspeech-medium.onnx"
    printf '%s  %s\n' 6f52a751e2349abe7a76735eb09dc1875298c77ea2342ffd2fef79ff81b87f22 \
        "$staging/en_US-ljspeech-medium.onnx" | sha256sum -c -
    curl --fail --silent --show-error --location --connect-timeout 10 --max-time 60 --proto '=https' --proto-redir '=https' \
        "$base/en_US-ljspeech-medium.onnx.json" -o "$staging/en_US-ljspeech-medium.onnx.json"
    printf '%s  %s\n' 0668112b8b3ac5bb4b12c2b1a366776a \
        "$staging/en_US-ljspeech-medium.onnx.json" | md5sum -c -
    curl --fail --silent --show-error --location --connect-timeout 10 --max-time 60 --proto '=https' --proto-redir '=https' \
        "$base/MODEL_CARD" -o "$staging/MODEL_CARD"
    grep -Fq 'License: public domain' "$staging/MODEL_CARD"
    grep -Fq 'Trained from scratch' "$staging/MODEL_CARD"
    for file in en_US-ljspeech-medium.onnx en_US-ljspeech-medium.onnx.json MODEL_CARD; do
        if [[ -e "$voices/$file" ]]; then
            echo "Refusing to overwrite existing voice file: $voices/$file" >&2
            exit 1
        fi
        mv -- "$staging/$file" "$voices/$file"
    done
fi

"$uv_bin" pip install --python "$python_bin" --target "$packages" -r requirements/local-tts.lock
PYTHONPATH="$packages${PYTHONPATH:+:$PYTHONPATH}" "$python_bin" - <<'PY'
from piper import PiperVoice
from pathlib import Path
voice = Path('.tools/local-tts/voices/en_US-ljspeech-medium.onnx')
PiperVoice.load(voice, use_cuda=False)
print(f'Piper CPU voice verified: {voice}')
PY
echo 'Local Piper setup complete. The isolated package and voice are ignored by Git.'
