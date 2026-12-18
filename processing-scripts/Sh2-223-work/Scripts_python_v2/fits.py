import numpy as np
def read_fits(path):
    with open(path,'rb') as f:
        hdr={}
        while True:
            blk=f.read(2880)
            done=False
            for i in range(0,2880,80):
                card=blk[i:i+80].decode('ascii','ignore')
                k=card[:8].strip()
                if k=='END': done=True;break
                if '=' in card[:10]:
                    v=card[10:].split('/')[0].strip().strip("'").strip()
                    hdr[k]=v
            if done: break
        bitpix=int(hdr['BITPIX']); n1=int(hdr['NAXIS1']); n2=int(hdr['NAXIS2']); n3=int(hdr.get('NAXIS3',1))
        dt={-32:'>f4',16:'>i2',8:'u1',32:'>i4'}[bitpix]
        a=np.frombuffer(f.read(n1*n2*n3*abs(bitpix)//8),dtype=dt).reshape(n3,n2,n1).astype('float32')
        if bitpix==16:
            a=(a+float(hdr.get('BZERO',0)))*float(hdr.get('BSCALE',1))
    return a,hdr

def write_fits(path,a):
    import numpy as np
    a=np.asarray(a,dtype='>f4')
    if a.ndim==2: a=a[None]
    n3,h,w=a.shape
    cards=['SIMPLE  =                    T','BITPIX  =                  -32']
    cards.append('NAXIS   = %20d'%(3 if n3>1 else 2))
    cards.append('NAXIS1  = %20d'%w); cards.append('NAXIS2  = %20d'%h)
    if n3>1:
        cards.append('NAXIS3  = %20d'%n3); cards.append("CTYPE3  = 'RGB     '")
    cards.append('END')
    hdr=''.join(c.ljust(80) for c in cards)
    hdr=hdr.ljust(((len(hdr)+2879)//2880)*2880)
    with open(path,'wb') as f:
        f.write(hdr.encode('ascii')); f.write(a.tobytes())
        pad=(-a.nbytes)%2880
        f.write(b'\0'*pad)
