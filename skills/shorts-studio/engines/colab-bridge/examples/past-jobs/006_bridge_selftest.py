import os, torch
print("bridge helper self-test on", torch.cuda.get_device_name(0) if torch.cuda.is_available() else "CPU")
open(os.path.join(os.environ["JOB_OUT"], "ok.txt"), "w").write("ok\n")
