import struct
b=open('/home/user/kh1boss/xa_ex_3010.mdls','rb').read(); p=2196992+16+0x191f0; end=p+0x1834
S=[]
while b[p:p+4]==b'SeSe':
    i,n=struct.unpack_from('<II',b,p+8); S.append((i,b[p+16:p+16+n])); p+=16+n
if __name__=='__main__':
    print(hex(end-p),b[p:end][:32].hex())
    for i,x in S: print(hex(i),i,len(x),x[:64].hex(' '))
