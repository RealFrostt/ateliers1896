import voir
base=sum(len(voir.F[q['nom']]) for m in voir.J.values() for q in m['modeles']);print('faces en jeu (couches comprises), un exemplaire de chaque:',base, 'moyenne',base/len(voir.J));import sys
print({i:sum(len(voir.F[q['nom']]) for q in voir.J[i]['modeles']) for i in voir.J})
