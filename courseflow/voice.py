"""Optional local neural speech. No enrollment, uploaded text or speaker recordings."""

import io
import wave
from dataclasses import dataclass
from functools import lru_cache

from .assets import VOICE, check_voice
from .common import Problem, digest, load, require, save, write_json

HZ = 24000
SAMPLES_PER_MS = HZ // 1000
PHONES = {
    "AA": "ɑ",
    "AE": "æ",
    "AH": "ʌ",
    "AO": "ɔ",
    "AW": "W",
    "AY": "I",
    "B": "b",
    "CH": "ʧ",
    "D": "d",
    "DH": "ð",
    "EH": "ɛ",
    "ER": "ɜɹ",
    "EY": "A",
    "F": "f",
    "G": "ɡ",
    "HH": "h",
    "IH": "ɪ",
    "IY": "i",
    "JH": "ʤ",
    "K": "k",
    "L": "l",
    "M": "m",
    "N": "n",
    "NG": "ŋ",
    "OW": "O",
    "OY": "Y",
    "P": "p",
    "R": "ɹ",
    "S": "s",
    "SH": "ʃ",
    "T": "t",
    "TH": "θ",
    "UH": "ʊ",
    "UW": "u",
    "V": "v",
    "W": "w",
    "Y": "j",
    "Z": "z",
    "ZH": "ʒ",
}
WEAK = {
    "the": "ðə",
    "an": "ən",
    "a": "ə",
    "and": "ənd",
    "for": "fəɹ",
    "to": "tə",
    "of": "əv",
    "at": "æt",
    "in": "ɪn",
    "it": "ɪt",
    "is": "ɪz",
    "as": "æz",
    "are": "ɑɹ",
    "you": "ju",
    "we": "wi",
    "your": "jʊɹ",
    "from": "fɹəm",
    "that": "ðæt",
    "with": "wɪð",
    "be": "bi",
    "can": "kən",
    "by": "bI",
    "on": "ɑn",
    "its": "ɪts",
}
PUNCT = '.,!?;:—…“”"()'
# Bump for rendering changes. Documentation, packaging and unrelated edits
# must not make a portable set of approved readings unusable.
PROFILE = digest(["studio-3", VOICE, PHONES, WEAK])


@dataclass
class Take:
    words: list[int]
    duration: int
    pcm: bytes = b""
    levels: dict | None = None


def wav(pcm):
    output = io.BytesIO()
    with wave.open(output, "wb") as f:
        f.setparams((1, 2, HZ, 0, "NONE", ""))
        f.writeframes(pcm)
    return output.getvalue()


def valid_take(take, count):
    return (
        isinstance(take.duration, int)
        and 0 < take.duration <= 120_000
        and len(take.pcm) == take.duration * 2 * SAMPLES_PER_MS
        and isinstance(take.words, list)
        and len(take.words) == count
        and all(isinstance(v, int) for v in take.words)
        and 0 <= take.words[0] < take.duration
        and take.words[-1] < take.duration
        and all(x < y for x, y in zip(take.words, take.words[1:]))
    )


def phonetic(arpabet):
    phones = []
    for p in arpabet:
        if p in ("AH0", "ER0"):
            phones.append("ə" if p == "AH0" else "əɹ")
            continue
        stress = {"1": "ˈ", "2": "ˌ"}.get(p[-1], "")
        try:
            phones.append(stress + PHONES[p.rstrip("012")])
        except KeyError as e:
            raise Problem(f"Unknown pronunciation symbol {p}") from e
    return "".join(phones)


@lru_cache(maxsize=2)
def dictionary(folder):
    entries = {}
    with (folder / "cmudict.dict").open(encoding="utf-8") as source:
        for line in source:
            word, *phones = line.partition("#")[0].split()
            if "(" not in word:
                entries[word] = phones
    return entries


def term(word):
    return word.lower().replace("’", "'").strip(PUNCT)


def respell(text, pronunciations):
    """Overrides are plain spoken words. Prefix exact model phonemes with /."""
    return {k: pronunciations[k] for k in {term(w) for w in text.split()} if k in pronunciations}


def pronounce(text, entries, overrides):
    sentence, offsets = "", []
    words = text.split()
    for i, raw in enumerate(words):
        word = term(raw)
        require(word, f"Attach punctuation to a word in {raw!r}")
        if i:
            sentence += " "
        offsets.append(1 + len(sentence))
        parts = []
        value = overrides.get(word, word)
        if value.startswith("/"):
            parts.append(value[1:])
        else:
            for sub in value.lower().replace("-", " ").split():
                if sub == "the" and i + 1 < len(words) and term(words[i + 1])[:1] in "aeiou":
                    parts.append("ði")
                elif sub in WEAK:
                    parts.append(WEAK[sub])
                elif sub in entries:
                    parts.append(phonetic(entries[sub]))
                elif sub.endswith("'s") and sub[:-2] in entries:
                    parts.append(phonetic(entries[sub[:-2]]) + "z")
                else:
                    raise Problem(
                        f"Write {sub!r} in spoken words or add a pronunciation for {word!r}"
                    )
        require(all(parts) and parts, f"Empty pronunciation for {word}")
        sentence += " ".join(parts)
        sentence += "".join(c for c in raw[len(raw.rstrip(PUNCT)) :] if c in ".,!?;:—…")
    require(
        2 <= len(sentence) <= 510, f"Split the spoken passage ({len(sentence)} phonemes, limit 510)"
    )
    return sentence, offsets


def normalize(sound, np):
    import pyloudnorm
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    from scipy.signal import resample_poly

    # Normalize each passage. Smooth lookahead controls brief peaks with
    # headroom left over after reconstruction at four times the sample rate.
    audio = sound.astype(np.float64)
    edge = np.linspace(0, 1, min(240, len(audio) // 2))
    audio[: len(edge)] *= edge
    audio[-len(edge) :] *= edge[::-1]
    meter = pyloudnorm.Meter(HZ, block_size=min(0.4, len(audio) / HZ * 0.8))
    level = meter.integrated_loudness(audio)
    peak = np.max(np.abs(resample_poly(audio, 4, 1)))
    require(np.isfinite(level) and peak > 0, "Speech renderer returned silence")
    for _ in range(2):
        audio *= 10 ** ((-20 - level) / 20)
        envelope = maximum_filter1d(np.abs(audio), size=1201, origin=410)
        limiter = np.minimum(1.0, 0.735 / np.maximum(envelope, 1e-9))
        audio *= uniform_filter1d(limiter, size=241)
        level = meter.integrated_loudness(audio)
        if abs(level + 20) < 0.08:
            break
    peak = np.max(np.abs(resample_poly(audio, 4, 1)))
    gain = min(1.0, 0.77 / peak)
    audio *= gain
    return np.rint(audio * 32767).astype("<i2").tobytes(), {
        "lufs": round(float(meter.integrated_loudness(audio)), 2),
        "peak_db": round(float(20 * np.log10(peak * gain)), 2),
    }


class Studio:
    """Expose the model's own duration tensor in memory, keeping the download intact."""

    def __init__(self, folder):
        try:
            import numpy as np
            import onnx
            import onnxruntime as ort
            import pyloudnorm  # noqa: F401
            import scipy.signal  # noqa: F401
        except ImportError as e:
            raise Problem("Install requirements-voice.txt for local narration") from e
        check_voice(folder)
        self.np = np
        self.entries = dictionary(folder)
        self.vocab = load(folder / "tokenizer.json")["model"]["vocab"]
        self.style = sum(
            weight * np.fromfile(folder / f"am_{name}.bin", "<f4").reshape(-1, 256)
            for name, weight in (("eric", 0.35), ("fenrir", 0.65))
        )
        model = onnx.load(folder / "model.onnx", load_external_data=False)
        model.graph.output.append(
            onnx.helper.make_tensor_value_info(
                "/encoder/Clip_output_0", onnx.TensorProto.FLOAT, [1, "sequence_length"]
            )
        )
        options = ort.SessionOptions()
        options.intra_op_num_threads = 3
        options.inter_op_num_threads = 1
        self.session = ort.InferenceSession(
            model.SerializeToString(), sess_options=options, providers=["CPUExecutionProvider"]
        )

    def read(self, text, overrides, speed):
        np = self.np
        phones, offsets = pronounce(text, self.entries, overrides)
        try:
            tokens = [0, *(self.vocab[c] for c in phones), 0]
        except KeyError as e:
            raise Problem(f"Unsupported phoneme {e}") from e
        signal, lengths = self.session.run(
            None,
            {
                "input_ids": np.array([tokens], dtype=np.int64),
                "style": self.style[[len(phones) - 1]],
                "speed": np.array([speed], dtype=np.float32),
            },
        )
        samples = signal[0]
        # A frame from this pinned graph is 600 samples at 24 kHz.
        cuts = np.insert(np.cumsum(lengths[0].astype(int)), 0, 0) * 600
        require(
            cuts[-1] == len(samples) and len(cuts) == len(tokens) + 1,
            "Model alignment does not span its waveform",
        )
        # Remove excess leading quiet while keeping the first consonant intact.
        audible = np.flatnonzero(np.abs(samples) > 0.004)
        require(audible.size > 0, "Check the speech input")
        trim = max(0, min(int(cuts[1]), int(audible[0])) // SAMPLES_PER_MS - 100)
        words = [int(cuts[i]) // SAMPLES_PER_MS - trim for i in offsets]
        samples = samples[trim * SAMPLES_PER_MS :]
        pcm, levels = normalize(samples, np)
        return Take(words, len(samples) // SAMPLES_PER_MS, pcm, levels)


def estimate(text, speed):
    """A silent, seekable rehearsal for rapid edits without a voice installation."""
    elapsed, starts = 120.0, []
    for word in text.split():
        starts.append(round(elapsed))
        elapsed += (180 + 39 * min(len(word), 14) + (220 if word[-1] in ".,?!;:" else 0)) / speed
    return Take(starts, round(elapsed) + 120)


class Narrator:
    def __init__(self, cache, assets=None, *, takes=None):
        self.cache = cache
        self.assets = assets
        self.takes = takes
        self.studio = None
        self.bundle = None
        self.hits = self.misses = 0
        self.used = set()

    def __enter__(self):
        # Index a large ZIP once. Reopening it for every passage is quadratic.
        if self.takes and self.takes.is_file():
            from zipfile import ZipFile

            self.bundle = ZipFile(self.takes)
        return self

    def __exit__(self, *args):
        if self.bundle:
            self.bundle.close()
            self.bundle = None

    @property
    def voiced(self):
        return bool(self.assets or self.takes)

    def take(self, cue, lexicon):
        text, speed = cue["say"], cue.get("speed", 0.8)
        if not self.voiced:
            return estimate(text, speed)
        overrides = respell(text, {**lexicon, **cue.get("pronounce", {})})
        key = digest([PROFILE, text, speed, overrides])
        self.used.add(key)
        if self.takes and self.takes.is_file():
            from .packs import reading

            take = reading(self.bundle or self.takes, key)
            require(valid_take(take, len(text.split())), "Wrong word count in take pack")
            self.hits += 1
            return take
        folder = self.takes or self.cache
        folder = folder / "speech"
        require(not folder.is_symlink(), "Speech input cannot be a link")
        info = folder / f"{key}.json"
        path = folder / f"{key}.wav"
        if path.is_file() and info.is_file() and not (path.is_symlink() or info.is_symlink()):
            try:
                record = load(info)
                data = path.read_bytes()
                if record["sha256"] == digest(data) and data == wav(data[44:]):
                    take = Take(record["words"], record["duration"], data[44:], record["levels"])
                    if valid_take(take, len(text.split())) and record["timing"] == digest(
                        [key, take.words, take.duration, take.levels, record["sha256"]]
                    ):
                        self.hits += 1
                        return take
            except (ValueError, KeyError, TypeError, IndexError, OSError):
                pass
        require(self.assets, f"Missing or invalid speech take {key}. Rebuild with --voice.")
        if self.studio is None:
            self.studio = Studio(self.assets)
        take = self.studio.read(text, overrides, speed)
        require(valid_take(take, len(text.split())), "Invalid generated word alignment")
        data = wav(take.pcm)
        checksum = digest(data)
        save(path, data)
        write_json(
            info,
            {
                "words": take.words,
                "duration": take.duration,
                "levels": take.levels,
                "sha256": checksum,
                "timing": digest([key, take.words, take.duration, take.levels, checksum]),
            },
        )
        self.misses += 1
        return take
