import os,subprocess,time,sys
W='/tmp/tibeb';OUT=os.environ['JOB_OUT'];os.makedirs(OUT,exist_ok=True)
def sh(c,**e): subprocess.run(c,shell=True,check=True,cwd=W,env=dict(os.environ,**e))
t=time.time()
sh('timeout 1600 node render.mjs video piece5.mp4',BROWSER=open(W+'/exe.txt').read(),MODE='chrome-for-testing',RANGE='975-1169',SCALE='1')
m='piece 5 frames 975-1169: %d s'%(time.time()-t);print(m);open(OUT+'/report.txt','w').write(m)
