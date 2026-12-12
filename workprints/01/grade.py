import cv2 as cv,numpy as np,sys,glob,os
cv.setNumThreads(2)
def grade(im,n):
 H,W=im.shape[:2];y,x=np.mgrid[-1:1:H*1j,-1:1:W*1j].astype('f');f=im.astype('f')/255
 bloom=np.maximum(f-.79,0)**1.1
 for rad,amount in ((.004,.48),(.021,.35),(.086,.26)):
  b=cv.resize(bloom,(180,100),interpolation=3);f+=amount*cv.resize(cv.GaussianBlur(b,(0,0),180*rad),(W,H))
 f*=np.clip(1.075-.105*(x*x+y*y),0,1.1)[:,:,None]
 f+=np.array([.034,.018,.006],np.float32)*(1-f)**2
 f+=np.random.default_rng(n).normal(0,.009,(H,W,1)).astype('f');return np.clip(f*255,0,255).astype('uint8')
if __name__=='__main__':
 for i,name in enumerate(sorted(glob.glob(sys.argv[1]))):cv.imwrite('p%04d.jpg'%i,grade(cv.imread(name),i),[1,94])
