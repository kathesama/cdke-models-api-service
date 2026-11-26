# DEI-5 local model artifacts

The selected generation artifacts are pinned in `models/manifest.yaml`. Both
weights live outside Git and image layers under the configured model store.
`scripts/fetch_models.py` checks the exact Hugging Face commit, the declared
license tag, the expected large-file sizes and SHA-256 digests. A successful
download is an integrity check, not a vLLM compatibility or performance result.

| Model | Publisher and artifact | Quantization | License source |
|---|---|---|---|
| Qwen3 14B | [Qwen/Qwen3-14B-AWQ](https://huggingface.co/Qwen/Qwen3-14B-AWQ) | AWQ 4-bit | Apache-2.0 in the repository metadata and LICENSE |
| Gemma 3 12B | [ISTA-DASLab/gemma-3-12b-it-GPTQ-4b-128g](https://huggingface.co/ISTA-DASLab/gemma-3-12b-it-GPTQ-4b-128g) | GPTQ 4-bit symmetric, group 128, compressed-tensors | The checkpoint is tagged `gemma` and retains the [Gemma terms](https://gemma.ai/resources/terms/). Its card reports direct vLLM evaluation. |

The selected Gemma GPTQ artifact has four pinned Safetensors shards and a
`compressed-tensors` configuration. An earlier reviewed candidate,
`pytorch/gemma-3-12b-it-AWQ-INT4` at commit
`4f826e61c9161ea2717491ccb5ee6ecac9b7d67f`, failed a direct vLLM load
because its config requires `TensorCoreTiledLayout`, which TorchAO 0.18.0
removed. A second checkpoint, `pytorch/gemma-3-12b-it-INT4` at commit
`f55137ff3ef4ca01d1cb97b924dd7c505cd38cc9`, passed artifact integrity
and loaded through vLLM/TorchAO, but both completions and chat emitted only
`<pad>` token ID 0. Its direct benchmark was rejected, with a sanitized
12-token diagnostic in `../sdd/changes/DEI-2/DEI-5-gemma-torchao-invalid.json`.
The rejected files remain in external storage for audit. Only a checkpoint
that produces valid text and matches the pinned revision/hash is eligible for
comparative runs. Qwen AWQ and Gemma GPTQ use different quantization methods,
so the evaluation must disclose that difference.

For this host, the Windows Python Hugging Face client did not validate the
endpoint's certificate chain. Ubuntu WSL2 did validate it. Use the pinned
`huggingface_hub` client from a WSL2 virtual environment with normal TLS
verification. No insecure TLS flag or token is needed for these two public
repositories. A failed transfer can be rerun against the same local directory;
the client retains partial chunks.

```bash
python3 -m venv ~/.venvs/cdke-hf-0.36.2
~/.venvs/cdke-hf-0.36.2/bin/python -m pip install 'huggingface_hub==0.36.2'
export HF_HOME=/mnt/d/models/diplomado/.hf-cache
~/.venvs/cdke-hf-0.36.2/bin/python scripts/fetch_models.py \
  --model Qwen/Qwen3-14B-AWQ --root /mnt/d/models/diplomado
~/.venvs/cdke-hf-0.36.2/bin/python scripts/fetch_models.py \
  --model ISTA-DASLab/gemma-3-12b-it-GPTQ-4b-128g --root /mnt/d/models/diplomado
```

Run these commands from the CDKE repository root mounted in Ubuntu. The
same command with `--verify-only` checks local bytes and revision metadata
without requesting the Hub or starting a download. The
separate `benchmarks/workload-v1.json` is synthetic and contains no final
evaluation questions. The real RTX 5090 observations are in the
`../sdd/changes/DEI-2/DEI-5-qwen-final-*` and
`../sdd/changes/DEI-2/DEI-5-gemma-gptq-final-*` reports. Each model has
30 valid direct-vLLM and 30 final-gateway measurements with the same pinned
manifest, workload and runtime lock. The two quantization methods differ,
so interpret the results as deployed-profile comparisons.
