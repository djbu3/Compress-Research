from learn import *
if __name__=='__main__':
    r=train_rows('dev');g=train_rows('seed');b=train_rows('adaptive')
    for k,m in {'E5':fit(r,g+b),'Pre5':fit(r,g+b,True)}.items():
        emit('models/'+k+'.json',m)
