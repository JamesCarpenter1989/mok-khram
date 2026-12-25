import sys; sys.path.insert(0,'/home/claude/hm/work_leng/build/scripts')
exec(open('/home/claude/hm/work_leng/build/scripts/cands.py').read().split('for k in sys')[0])
FINAL=dict(tg=C['C'][0],seed=C['C'][1],p=dict(epi=1.45,lid=1.1),hp=dict(extra=True))   # the user's choice: C, proportions untouched
if __name__=='__main__':
    q=len(sys.argv)>1 and sys.argv[1]=='q'
    candidate('final',FINAL['tg'],FINAL['seed'],FINAL['p'],FINAL['hp'],**(dict(which='cq',w=440,h=550,spp=24) if q else dict(which='cqp',w=720,h=900,spp=72)))
    import shutil
    if not q: Image.open('/tmp/w/fg_final.png').save('/home/claude/hm/char/face_final.jpg',quality=93)
    shutil.copy('/tmp/w/cand_final.npz',ICT+'leng_face.npz')
