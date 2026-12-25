import os;os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import cv2,numpy as np,sys
E='/home/claude/hm/env/';O='/home/claude/hm/live/site/assets/'
sun=sys.argv[1] if len(sys.argv)>1 else E+'sun.png'
import subprocess
import OpenEXR;d=OpenEXR.File(E+'depth.exr').channels()['RGBA'].pixels[:,:,0];d=np.clip(d,.5,400).astype(np.float64);l=np.log(d/.5)/np.log(800.);q=np.round(l*65535).astype(np.uint32)
rgb=np.zeros(d.shape+(3,),np.uint8);rgb[...,2]=q>>8;rgb[...,1]=q&255;cv2.imwrite(O+'depth.png',rgb,[16,9]);print('depth',d.shape,d.min(),d.max())
s=cv2.imread(sun);cv2.imwrite(O+'plate.webp',s,[64,90]);n=cv2.imread(E+'nosun.png') if os.path.exists(E+'nosun.png') else cv2.convertScaleAbs(s,alpha=.45)
small=cv2.resize(s,(n.shape[1],n.shape[0]),interpolation=cv2.INTER_AREA).astype(np.float32);r=np.clip((n.astype(np.float32)+2)/(small+2),.12,1);r=cv2.GaussianBlur(r,(0,0),1.0);cv2.imwrite(O+'ratio.webp',(r*255).astype(np.uint8),[64,92]);print('ratio mean',r.mean((0,1)))
