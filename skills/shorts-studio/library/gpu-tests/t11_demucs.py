# TEST t11_demucs: split a song into vocals/drums/bass/other (--asset song.wav). ~3 GB VRAM.
from gputest_helpers import *
pip("demucs"); sh("python3 -m demucs -n htdemucs --two-stems=vocals -o %s/stems %s" % (OUT, asset("song.wav")))
sh("find %s/stems -name '*.wav' | head")
