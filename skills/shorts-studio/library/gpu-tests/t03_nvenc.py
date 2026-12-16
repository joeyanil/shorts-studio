# TEST t03_nvenc: encode 3 s of 1080x1920 with h264_nvenc and read it back.
from gputest_helpers import *
sh("ffmpeg -y -loglevel error -f lavfi -i testsrc2=s=1080x1920:r=30:d=3 -c:v h264_nvenc -preset p5 -b:v 12M -pix_fmt yuv420p %s/nv.mp4" % OUT)
sh("ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames -of csv=p=0 %s/nv.mp4" % OUT)
