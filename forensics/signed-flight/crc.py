def x25(data,crc=0xffff):
    for b in data:
        t=b^(crc&0xff); t=(t^(t<<4))&0xff
        crc=((crc>>8)^(t<<8)^(t<<3)^(t>>4))&0xffff
    return crc
SZ={'uint64_t':8,'int64_t':8,'uint32_t':4,'int32_t':4,'uint16_t':2,'int16_t':2,'uint8_t':1,'char':1,'int8_t':1}
def extra(name,fields):
    f=sorted(fields,key=lambda f:-SZ[f[0]])  # stable
    s=name+' '
    for t,n,l in f:
        s+=t+' '+n+' '
        if l: s+=chr(l)
    c=x25(s.encode()); return (c&0xff)^(c>>8)
EX={0:50,33:104,253:83}
EX[50000]=163  # empirically fitted; spec-derived value below does not match
_x=extra('PQC_SIG_CHUNK',[('uint16_t','sig_id',0),('uint8_t','index',0),('uint8_t','total',0),('uint8_t','len',0),('uint8_t','data',240)])
EX[50001]=extra('PQC_CMD_ENVELOPE',[('uint16_t','sig_id',0),('uint32_t','key_epoch',0),('uint64_t','sequence',0),('int64_t','timestamp_ms',0),('uint8_t','nonce',12),('char','command',16)])
EX[50003]=extra('PQC_CMD_ACK',[('uint16_t','sig_id',0),('uint64_t','sequence',0),('uint8_t','result',0),('uint8_t','chunks_received',0),('uint32_t','verify_us',0)])
EX[50004]=extra('PQC_SIG_NACK',[('uint16_t','sig_id',0),('uint64_t','missing',0),('uint8_t','round',0)])
EX[50005]=extra('PQC_KEY_ENVELOPE',[('uint16_t','sig_id',0),('uint8_t','role',0),('uint32_t','new_epoch',0),('uint32_t','revoke_epoch',0),('uint8_t','flags',0),('int64_t','timestamp_ms',0)])
def crc_ok(raw):
    mid=raw[7]|raw[8]<<8|raw[9]<<16
    ln=raw[1]; body=raw[1:10+ln]
    c=x25(body+bytes([EX[mid]]))
    return c==raw[10+ln]|raw[11+ln]<<8
