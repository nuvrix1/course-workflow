"""Explicit, hash-pinned public asset setup. Builds never fetch resources."""

import io
import tarfile
import urllib.request
from pathlib import Path

from .common import digest, file_hash, inside, require, save

REPOSITORY = "https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX"
REVISION = "1939ad2a8e416c0acfeecc08a694d14ef25f2231"
BASE = f"{REPOSITORY}/resolve/{REVISION}/"
LEXICON = "https://raw.githubusercontent.com/cmusphinx/cmudict/74790861f652b15e4ac49015a90074ad62a27690/cmudict.dict"
FONT = "https://registry.npmjs.org/@fontsource-variable/nunito/-/nunito-5.3.1.tgz"
FONT_HASH = "26996c2899a4d8721da396b520605ba682a7c91b06cdd69eac0bfba4f9206c49"
FONT_FILES = {
    "assets/nunito.woff2": "ba344451eab25b217a165363b1982048a5e5830a0daf36577973955a04cac793",
    "assets/OFL.txt": "40991bfa02ac620aae16dc527f3c47765a25e43f270d4c301ee6ab663a8d9015",
}
# The study editions have interactive Notes. Projects can select reviewed
# modules, but cannot supply arbitrary scripts or styles for the reader.
NOTE_MODELS = {
    "electronics": {
        "models.js": "770ffd1a6934e1d9320254f7df79c6e28ab9d843127adcd6a47a4db8b9c75fa5",
        "models.css": "a2e754d2e72de93819be103287a395214e6795faff2088a227b739b92dd3fcc9",
    },
    "linear-algebra": {
        "models.js": "27eb26e98a944f19b822ccecd54723b31d7580b9b68b5f8670fcfdb6f8685c18",
        "models.css": "771a6ca7bf0fd8e134f47f2b51271c0bf251ae618fca996b0601fb3e60d1cfa2",
    },
}


def model_files(project, name):
    if name is None:
        return {}
    require(isinstance(name, str) and name in NOTE_MODELS, "Unknown Notes models")
    files = {}
    for path, expected in NOTE_MODELS[name].items():
        data = inside(project, path).read_bytes()
        require(digest(data) == expected, f"Unreviewed Notes models in {path}")
        files[path] = data
    return files


VOICE = {
    "model.onnx": (
        BASE + "onnx/model.onnx",
        "8fbea51ea711f2af382e88c833d9e288c6dc82ce5e98421ea61c058ce21a34cb",
    ),
    "am_eric.bin": (
        BASE + "voices/am_eric.bin",
        "e8b5be17edd1e3636901ce7598baafe2dc8dd8ff707a0c23bf9e461add7e2832",
    ),
    "am_fenrir.bin": (
        BASE + "voices/am_fenrir.bin",
        "c27989f741f7ee34d273a39d8a595cc0837d35f5ced9a29b7cc162614616df43",
    ),
    "tokenizer.json": (
        BASE + "tokenizer.json",
        "77a02c8e164413299b4b4c403b14f8e0e1c1b727db4d46a09d6327b861060a34",
    ),
    "cmudict.dict": (LEXICON, "81917843c7f44ce2b094ac63873c2c7a4cf802040792c455ba3ca406891c3d22"),
}


def check_voice(folder):
    for name, (_, expected) in VOICE.items():
        path = folder / name
        require(
            path.is_file() and not path.is_symlink() and file_hash(path) == expected,
            f"Missing or unverified {name}. Run the assets command in a clean directory.",
        )


def fetch(folder, name, url, expected):
    path = Path(folder) / name
    if path.exists():
        require(
            path.is_file() and not path.is_symlink() and file_hash(path) == expected,
            f"Unrecognized existing {name}. Use an empty directory.",
        )
        return
    with urllib.request.urlopen(url, timeout=180) as response:
        require(response.geturl().startswith("https://"), "Expected a secure download")
        data = response.read(350_000_000)
    require(digest(data) == expected, f"Checksum mismatch for {name}")
    save(path, data)


def install(folder, *, voice=True, font=True):
    if font:
        fetch(folder, "nunito.tar.gz", FONT, FONT_HASH)
    if voice:
        for name, (url, expected) in VOICE.items():
            fetch(folder, name, url, expected)


def typeface_files(folder):
    """Read only the two licensed assets from a complete engineering edition."""
    data = {
        "assets/nunito.woff2": inside(folder, "nunito.woff2").read_bytes(),
        "assets/OFL.txt": inside(folder, "nunito-OFL.txt").read_bytes(),
    }
    require({k: digest(v) for k, v in data.items()} == FONT_FILES, "Unverified Nunito files")
    return data


def typeface(folder):
    if not (folder / "nunito.tar.gz").exists():
        return typeface_files(folder)
    archive = (folder / "nunito.tar.gz").read_bytes()
    require(digest(archive) == FONT_HASH, "Verify the font with the assets command")
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:gz") as bundle:
        return {
            "assets/nunito.woff2": bundle.extractfile(
                "package/files/nunito-latin-wght-normal.woff2"
            ).read(),
            "assets/OFL.txt": bundle.extractfile("package/LICENSE").read(),
        }
