# GPU test library (queue with: python3 scripts/gpu/gpu_queue.py add PROJECT NAME --lib t10_whisper_words --why "..." [--asset FILE])
Written from memory, NOT yet run on the real Colab. The first run decides which need a fix. A test is PROVEN only after a real PASS recorded in notes/gpu_tests/status.json.
| lib name | asks the question | VRAM | needs asset |
|---|---|---|---|
| t01_env | what machine did we get | - | - |
| t02_chrome_webgl | does headless Chrome use the GPU for 3D | - | - |
| t03_nvenc | does NVENC encode 1080x1920 | - | - |
| t04_hf_download | Hugging Face download works + speed | - | - |
| t10_whisper_words | word-timed captions (faster-whisper large-v3) | ~4 GB | voice.wav |
| t11_demucs | split vocals/instruments | ~3 GB | song.wav |
| t12_musicgen_small | instrumental music from text | ~3 GB | - |
| t20_wan_t2v_1_3b | AI video clip 480p (Wan 2.1 1.3B) | ~8 GB | - |
| t30_openmotion_app | can the OpenMotion app start headless on Colab (optional) | - | - |
| t31_animate_export | does animate export a real MP4 on Colab | - | - |
