# Sean CUDA runtime receipt — 2026-11-26

Source workload: `cuda-matched-workload-20261124.md`, source commit `77c2bf443f6279b0667d2577d484dbdbf891b378`.

The run used an isolated clone-local Windows venv, Python 3.12, Torch 2.11.0+cu128. `mac-training-freeze-20261126.txt` captures the Mac `.venv-train` before selection; the constraints file excludes Mac-only appnope and replaces torch with CUDA build. Other dependency versions use the frozen Mac version when present; bitsandbytes was absent and resolved to 0.50.2. Pydantic was absent from the Mac freeze; current 2.14.4 required typing-extensions >=4.16, incompatible with the Mac pin 4.15.0, so the latest compatible 2.13.5 was selected. Installs used only PyPI and the PyTorch cu128 index. The complete Windows resolution is `sean-cuda-freeze-20261126.txt` (SHA-256 `69357362bb0f15086302eebe1512f595eccb761dd4056ffdff88407370b7b6a4`). `pip check`: no broken requirements.

Imports passed for torch, transformers, peft, trl, datasets and bitsandbytes; torch 2.11.0+cu128, CUDA and BF16 true on RTX 4080; versions 5.7.0, 0.19.1, 1.3.0, 4.8.5 and 0.50.2 respectively. An offline local snapshot NF4/double-quant/BF16 model and tokenizer load completed on cuda:0. Triton was not installed; torch warned FLOP counting for Triton kernels would be unavailable. This smoke was not a training run.

Run outcome: pending a fresh slot, host and output-root check and training execution. No historical result is replaced.
