"""Run one independent custom window in its own network, without modifying the matrix."""
from run import *
import argparse
a=argparse.ArgumentParser()
a.add_argument('name',type=str)
a.add_argument('alg',choices=list('ABCDE'))
a.add_argument('--ues',type=int,default=3)
a.add_argument('--rep',type=int,default=0)
a.add_argument('--bytes',type=int,default=4200)
a.add_argument('--budget',type=int,default=106)
a.add_argument('--ms',type=int,default=10)
a.add_argument('--mode',type=int,default=0)
a.add_argument('--error',type=float,default=0)
a.add_argument('--lag',type=float,default=1)
a.add_argument('--quant',type=float,default=.5)
a.add_argument('--update',type=int,default=1)
a.add_argument('--tw',choices=['01','11','12','21'],default='12')
a.add_argument('--kind',choices=['ai','xr'],default='xr')
x=a.parse_args()
assert re.fullmatch('[a-zA-Z0-9_]+',x.name) and 1<=x.ues<=14 and 10<=x.budget<=106
assert 0<=x.mode<=5 and x.lag>=0 and x.quant>0 and x.update>=1 and 100<=x.bytes<=60000 and 1<=x.ms<=60
execute('custom-'+x.name,x.ues,x.rep,[dict(key=x.name+'-'+x.alg,alg=x.alg,kind=x.kind,db=x.ms,bytes=x.bytes,rb=x.budget,warm=48,qty=51,mode=x.mode,tw=x.tw,error=x.error,lag=x.lag,quant=x.quant,update=x.update)])
