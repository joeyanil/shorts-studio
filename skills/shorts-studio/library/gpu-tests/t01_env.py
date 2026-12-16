# TEST t01_env: what machine did we get? (GPU, driver, torch, ffmpeg+nvenc, node, disk, RAM). Written from memory; first Colab run may need a fix.
from gputest_helpers import *
sh("nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader")
sh("python3 -c \"import torch;print('torch',torch.__version__,'cuda',torch.cuda.is_available())\"")
sh("ffmpeg -hide_banner -encoders 2>/dev/null | grep -i nvenc | head -3")
sh("node -v; python3 -V; df -h /content | tail -1; free -g | head -2")
