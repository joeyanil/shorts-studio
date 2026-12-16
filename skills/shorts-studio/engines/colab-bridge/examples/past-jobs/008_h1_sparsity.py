# H1 on the Colab worker: runs the pre-registered experiment from lab/
import os, sys
sys.path.insert(0, os.path.join(os.getcwd(), "lab"))
import run
run.main(["selftest"])
run.main(["h1", "--seeds", "5", "--steps", "4000"])
