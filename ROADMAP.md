# ROADMAP

This file lists the planned improvements. Each line is intended to be ticked
off as the project matures.

## Near-term (next 1–2 months)

- [ ] Add `tests/` directory with Pytest covering utils (`validate_images`,
      `remove_duplicate`, `dataset_split`).
- [ ] Add `tests/test_model.py` checking the forward pass of `create_mobilenet`
      produces a `(B, 245)` output on random input.
- [ ] Add CI badge (GitHub Actions) running the lightweight tests.
- [ ] Add INT8 quantisation script using `torch.quantization`.

## Mid-term (next 3–6 months)

- [ ] TFLite export path (`export_tflite.py` → `.tflite`), side-by-side with the
      existing PyTorch-Lite export.
- [ ] `tests/test_inference.py` invoking `predict.py` on a dummy input.
- [ ] Replace PyQt5 desktop demo with a minimal Streamlit app.
- [ ] Add confusion-matrix figure for the 245-class validation set.

## Long-term (future work)

- [ ] Re-organise training scripts under a single `train.py` entry-point with
      `--backbone {mobilenet,resnet,cnn} --framework {tf,pt}`.
- [ ] Hook in the diffusion-style geometric refinement ideas from
      *“Superpixel-based Spatially-regularized Diffusion Learning”*
      (TGRS 2024) as an ablation.
- [ ] Re-evaluate the model under low-light / partial-occlusion conditions.
- [ ] Publish on arXiv (with co-author) once a manuscript exists.

---

If you'd like to take on any of these, please open a GitHub Issue first so we
can avoid duplicate work.
