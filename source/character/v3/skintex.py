import numpy as np, cv2
A='/home/claude/hm/npm/ara3d-data-1.4.0/package/assets/textures/'
a=cv2.imread(A+'skin_young_asian_male_bare.jpg').astype(np.float32)/255
# white sliver between the lips -> inpaint
r=slice(1920,1965); 
m=np.zeros(a.shape[:2],np.uint8); reg=a[1000:1110,1780:1900]; 
lip=(slice(985,1115),slice(1840,1890)); 
g=a[lip]; mask=((g.min(2)>.55)).astype(np.uint8)
# only thin things surrounded by red
red=(cv2.blur((a[:,:,2]-a[:,:,1]),(25,25))>.24)[lip]; m[lip]=cv2.dilate(mask*red.astype(np.uint8),np.ones((3,3),np.uint8)); print('sliver px',m.sum())
b=cv2.inpaint((a*255).astype(np.uint8),m,3,cv2.INPAINT_TELEA)
b=cv2.resize(b,(4096,4096),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255
lin=np.where(b<=.04045,b/12.92,((b+.055)/1.055)**2.4)
# boost local detail the 2k jpg lost
bl=cv2.GaussianBlur(lin,(0,0),14); lin=np.clip(bl*(lin/np.maximum(bl,1e-3))**1.45,0,1)
gain=np.array([.245,.345,.445],np.float32)  # BGR
out=lin*gain
# lips: calmer, browner
lum=out.mean(2,keepdims=True); rd=np.clip((lin[:,:,2:3]/np.maximum(lin[:,:,1:2],1e-3)-2.3)/1.2,0,1); out=out*(1-rd*.52)+(lum*np.array([.62,.72,1.55],np.float32))*rd*.52
s=np.where(out<=.0031308,out*12.92,1.055*np.maximum(out,1e-6)**(1/2.4)-.055)
cv2.imwrite('/home/claude/hm/char/tex/skin_tan.jpg',(np.clip(s,0,1)*255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,93])
print('mean cheek',s[2100:2300,3400:3500].mean((0,1))[::-1]*255)
