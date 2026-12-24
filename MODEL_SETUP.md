# Model setup / Cài model (v2.3.1)

The app exposes three chord quality modes. Only LOW is immediately usable after the private base runtime is installed. LOW uses Chordino if available, otherwise the explicitly labeled built-in CPU engine. MID and ULTRA never silently substitute another model. QM Vamp is a separate rhythm engine. Old BTC folders are retained but not offered as a fourth choice.

## MID — LV-Chordia

Settings > Model and engine folder: select your preferred folder. Click Install on MID, confirm the download and read its live log. This installs the published PyPI 1.1.0 snapshot and CPU PyTorch into `<engine root>/mid/.venv`, then runs a short C-major inference smoke test. Size of the LV-Chordia wheel is about 27 MB compressed; PyTorch and its dependencies add much more. No model files are included in this source archive or bootstrap EXE. If installation fails, consult the log. An existing environment is not overwritten automatically. Verify can reuse a trusted preinstalled environment.

## ULTRA — ChordFormer (experimental)

The [upstream project](https://github.com/mwaseemrandhawa/ChordFormer) describes a five-model research ensemble and a fixed CUDA GPU selection. It is not an installation-ready Windows dependency. No upstream code or weights are redistributed here. Before using it, obtain the source and authentic checkpoints with the appropriate permissions; review the source and upstream license/attribution terms. Place the trusted checkout in `<engine root>/ultra/source`, with all five `chordformer_head16(1.0,1.0)_s0.best.sdict` through `..._s4.best.sdict` in `source/cache_data/`. Prepare `<engine root>/ultra/.venv` using the upstream requirements in a compatible Python environment. The upstream code needs a device-aware adjustment rather than its fixed GPU index 5; use the actual inference API and make sure checkpoint loading maps to the selected device. This adjustment and the real checkpoints have **not** been executed or tested in this release. Use Settings > Verify only with code/checkpoints you trust. Verify runs an actual short C-major inference separately on available CPU/GPU devices. Missing files, model errors and failed tests leave the engine unavailable. Do not bypass the marker or install untrusted pickle checkpoints. A successful smoke test is not a general accuracy benchmark.

## Devices

The default MID installer is CPU-only. On NVIDIA, GPU inference requires a compatible CUDA PyTorch environment; on AMD, it requires a supported ROCm PyTorch environment. AMD support depends on OS, GPU, driver and PyTorch build; not all AMD cards are supported. DirectML/ONNX conversion is not implemented. Use CPU for any hardware when supported by that model. GPU is offered only after verified inference; Auto selects a verified GPU or CPU. CPU-only Sound Analyzer works independently of the AI models. All model environments are separate so conflicting dependencies do not overwrite each other. The GPUI preview reuses these Python adapters. Apple Metal/MPS model inference is not implemented; GPUI graphics acceleration is independent of AI inference.

## Tiếng Việt

- LOW: có sẵn sau khi chuẩn bị runtime, ưu tiên Chordino nếu đã cài; nếu chưa có thì hiển thị rõ Local CPU.
- MID: chọn thư mục engine, nhấn Cài, xác nhận tải và xem log; cài LV-Chordia 1.1.0 và PyTorch CPU riêng. Nếu đã có môi trường tin cậy thì dùng Kiểm tra.
- ULTRA: adapter thử nghiệm, chưa có bộ cài tự động. Cần source và 5 checkpoint chính thức, quyền sử dụng phù hợp và môi trường tương thích (xem đường dẫn trên). Upstream cố định GPU 5 nên phải điều chỉnh theo thiết bị thực tế. Chỉ báo sẵn sàng khi kiểm tra inference thành công. Không tự tải/ chạy model hoặc checkpoint chưa xác minh.
- NVIDIA CUDA và AMD ROCm là các lựa chọn GPU tùy cấu hình; chưa hỗ trợ DirectML. Chạy CPU là phương án cơ bản. Không khẳng định mọi GPU hoặc model đã chạy trên Windows.
- Sound Analyzer không cần PyTorch hay model ngoài. Không xóa model BTC cũ tự động.

References: [LV-Chordia source](https://github.com/openmirlab/lv-chordia), [published snapshot](https://pypi.org/project/lv-chordia/1.1.0/), [ChordFormer source](https://github.com/mwaseemrandhawa/ChordFormer).
