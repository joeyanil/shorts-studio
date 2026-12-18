import os,subprocess,time,sys
W='/tmp/tibeb';OUT=os.environ['JOB_OUT'];os.makedirs(OUT,exist_ok=True)
def sh(c,**e): subprocess.run(c,shell=True,check=True,cwd=W,env=dict(os.environ,**e))
t=time.time()
sh('timeout 1600 node render.mjs video piece1.mp4',BROWSER=open(W+'/exe.txt').read(),MODE='chrome-for-testing',RANGE='195-389',SCALE='1')
m='piece 1 frames 195-389: %d s'%(time.time()-t);print(m);open(OUT+'/report.txt','w').write(m)
