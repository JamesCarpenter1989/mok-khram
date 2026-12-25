def LR(d): 
    o={}
    for k,v in d.items():
        if '*' in k:
            for sd in 'lr': o[k.replace('*',sd)]=v['lr'.index(sd)] if isinstance(v,tuple) else v
        else: o[k]=v
    return o
WEIGHTS=LR({
 'macrodetails/asian-male-young':.94,'macrodetails/caucasian-male-young':.06,
 'macrodetails/universal-male-young-averagemuscle-averageweight':.30,
 'macrodetails/universal-male-young-averagemuscle-minweight':.40,
 'macrodetails/universal-male-young-maxmuscle-averageweight':.30,
 'head/head-oval':.20,'head/head-triangular':.0,'head/head-invertedtriangular':.30,
 'cheek/*-cheek-volume-decr':(.08,.14),'head/head-fat-decr':.15,'head/head-scale-horiz-decr':.08,'armslegs/*-hand-fingers-distance-incr':.6,'armslegs/*-hand-fingers-diameter-decr':.25,'cheek/*-cheek-bones-incr':(.22,.25),
 'chin/chin-width-decr':.15,'mouth/mouth-trans-backward':.18,'chin/chin-prominent-incr':.12,'chin/chin-height-incr':.12,'chin/chin-bones-incr':.1,'chin/chin-jaw-drop-decr':.1,
 'neck/neck-scale-horiz-incr':.05,
 'nose/nose-greek-decr':.12,'nose/nose-scale-horiz-incr':.0,'nose/nose-point-width-incr':.10,'nose/nose-scale-vert-incr':.05,'nose/nose-trans-in':.06,
 'eyes/*-eye-epicanthus-in':(.35,.30),'eyes/*-eye-eyefold-convex':(.15,.05),'eyes/*-eye-corner2-up':(.12,.18),'eyes/*-eye-height2-incr':(.35,.28),'eyes/*-eye-height1-incr':(.15,.12),
 'eyes/*-eye-height3-incr':.15,'eyes/*-eye-bag-decr':.2,
 'mouth/mouth-scale-horiz-incr':.05,'mouth/mouth-lowerlip-volume-decr':.18,'mouth/mouth-upperlip-volume-decr':.16,'mouth/mouth-lowerlip-height-decr':.12,'mouth/mouth-upperlip-height-decr':.12,'eyes/*-eye-scale-incr':.10,
 'ears/*-ear-wing-incr':(.12,.02),
})
SMILE=LR({'expression/units/asian/mouth-corner-puller':.66,'expression/units/asian/mouth-retraction':.12,'expression/units/asian/mouth-part-later':.0,
 'expression/units/asian/eye-left-slit':.20,'expression/units/asian/eye-right-slit':.25,'expression/units/asian/eyebrows-left-extern-up':.10,'cheek/*-cheek-trans-up':(.32,.25),'mouth/mouth-laugh-lines-in':.10})
