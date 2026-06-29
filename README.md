# TRSEnc

Reference Python prototype for **PTRS** (*padding-augmented transposed Reed–Solomon*) — a storage-level encoding framework for **post-encryption file recovery** against crypto-ransomware.

Associated publication (under review):

> **A Storage-Level Resilient Encoding Framework for Post-Encryption Recovery Against Crypto-Ransomware Attacks**  
> University of Bojnord — *Journal of Information Security and Applications*

## Overview

TRSEnc is the laboratory encoder/decoder used in the PTRS paper. It restructures a plaintext file into a single opaque on-disk object so that typical partial-encryption layouts from commodity ransomware may map to **bounded per-codeword damage** rather than contiguous loss of user-aligned byte runs.

**Encode pipeline**

1. Append **Metadata1** (JSON: original filename, path, size).
2. Apply systematic **Reed–Solomon** encoding with **(n, k) = (255, 223)** over GF(2⁸) (`reedsolo`).
3. **Transpose** the encoded byte layout to interleave logical content on disk.
4. Prepend **boundary padding** (copy of the file prefix; size set in `configs/configs.yaml`).
5. Append **Metadata2** (binary trailer: padding length and RS parameters).

**Decode pipeline** (reverse order): strip Metadata2 → remove padding → inverse transpose → RS decode → strip Metadata1.

## Requirements

- Python 3.9+
- See `requirements.txt` (`reedsolo`, `numpy`, `pyyaml`)

## Installation

```bash
git clone https://github.com/Alireza-Alipoor/TRSEnc.git
cd TRSEnc
pip install -r requirements.txt
pip install -e .
```

## Usage

Run from the repository root so relative paths resolve correctly.

**Encode** (prompts for input file path):

```bash
python pipeline/encode.py
```

**Recover** (prompts for corrupted encoded file path):

```bash
python pipeline/recover.py
```

**Configuration:** `configs/configs.yaml` — RS parameters (`nsize: 255`, `nsym: 32`), output directory, padding size, and Metadata2 delimiter.

Encoded artifacts are written under `artifacts/` by default (see `destination_directory` in the config).

## Relationship to the paper experiments

This repository contains the **encode/decode prototype** only.

Campaign spreadsheets, spatial corruption reports, LaTeX table generators, and VM ransomware runs are **not** stored here. For exact replication of the paper’s tables, contact the corresponding author listed in the manuscript or open an issue on this repository.

Recommended git tag for the manuscript snapshot: `v1.0.0-jisa-submission`.

## Safety and ethics

- Use only on **isolated test systems** and synthetic or expendable files.
- **Do not** commit or distribute ransomware binaries, victim data, or VM disk images in this repository.
- This software is for **defensive research and academic replication** only.

## Authors

- Alireza Alipoor
- Arian Shapasand  
- Milad Hazrati  
- University of Bojnord PTRS research team

## Citation

If you use this code, please cite the PTRS article (when available) and this repository:

```bibtex
@misc{trsenc2026,
  author       = {Alipoor, Alireza and Shapasand, Arian and Hazrati, Milad and {University of Bojnord PTRS Team}},
  title        = {{TRSEnc}: Reference prototype for {PTRS} storage encoding},
  year         = {2026},
  howpublished = {\url{https://github.com/Alireza-Alipoor/TRSEnc}},
  note         = {Python laboratory encoder/decoder for padding-augmented transposed Reed--Solomon (PTRS)}
}
```

## License

Academic use only until a formal open-source license is added. Contact the maintainers before production deployment.
