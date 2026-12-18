import base64
import glob
import json
import os
import sys

import torch

sys.path.insert(0, "src")

PART_SIZE = 60000  # Vercel inline upload limit per file argument
WEIGHT_KEYS = [
    "src_emb.weight", "tgt_emb.weight",
    "enc.weight_ih_l0", "enc.weight_hh_l0", "enc.bias_ih_l0", "enc.bias_hh_l0",
    "dec.weight_ih_l0", "dec.weight_hh_l0", "dec.bias_ih_l0", "dec.bias_hh_l0",
    "att_e.weight", "att_d.weight", "att_v.weight",
    "out.weight", "out.bias", "bridge.weight", "bridge.bias",
]


def quantize(tensor):
    flat = tensor.detach().reshape(-1).tolist()
    peak = max((abs(x) for x in flat), default=0)
    scale = peak / 127 if peak > 0 else 1.0
    packed = bytes(max(-127, min(127, round(x / scale))) & 0xFF for x in flat)
    return {"shape": list(tensor.shape), "scale": scale,
            "data": base64.b64encode(packed).decode()}


def write_parts(name, payload):
    data = json.dumps(payload, ensure_ascii=False).encode()
    parts = []
    for i in range(0, len(data), PART_SIZE):
        filename = f"{name}-{i // PART_SIZE}.part"
        with open(f"web/{filename}", "wb") as f:
            f.write(data[i:i + PART_SIZE])
        parts.append(filename)
    return parts


def main():
    checkpoint = torch.load("artifacts/model.pt", map_location="cpu", weights_only=True)
    state = checkpoint["state"]
    model = {
        "dev_chars": checkpoint["dev_chars"],
        "epoch": checkpoint["epoch"],
        "valid_top1": checkpoint["valid_top1"],
        "weights": {key: quantize(state[key]) for key in WEIGHT_KEYS},
    }

    lexicon = {}
    with open("data/train.tsv") as f:
        for line in f:
            roman, dev, _count = line.rstrip("\n").split("\t")
            if len(roman) <= 9:
                options = lexicon.setdefault(roman, [])
                if dev not in options and len(options) < 3:
                    options.append(dev)
    lexicon = dict(sorted(lexicon.items(), key=lambda kv: (len(kv[0]), kv[0]))[:20000])

    for stale in glob.glob("web/*.part") + ["web/model.json", "web/lexicon.json"]:
        if os.path.exists(stale):
            os.remove(stale)

    manifest = {
        "model_parts": write_parts("model", model),
        "lexicon_parts": write_parts("lexicon", lexicon),
    }
    with open("web/manifest.json", "w") as f:
        json.dump(manifest, f)
    print("epoch", checkpoint["epoch"], "lexicon", len(lexicon), manifest)


if __name__ == "__main__":
    main()
