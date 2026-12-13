from learn import *
if __name__=='__main__':
    r=train_rows('dev');g=train_rows('seed');c=train_rows('control')
    for k,m in {'E4':fit(r,g),'E5R':fit(r,g+c),'Graph':fit(g)}.items():
        emit('models/'+k+'.json',m)
