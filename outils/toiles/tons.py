"""Les neuf tons du bois : ceux du parquet, prolonges. Une image d'architecture ne garde que leur rapport au ton 5."""
import numpy as np
P_=np.array([(43,26,18),(51,31,21),(59,36,25),(71,44,30),(84,53,36),(97,62,43),(110,72,51),(123,83,60),(138,97,72)],float).mean(1);RT=P_/P_[5]
def accorde(k,f=.85):
    """ramene une clarte quelconque aux tons du parquet : moins de contraste, plus de noir ni de reflet a part"""
    k=1+(np.asarray(k,float)-1)*f;return RT[1:8][np.abs(k[...,None]-RT[1:8]).argmin(-1)]
