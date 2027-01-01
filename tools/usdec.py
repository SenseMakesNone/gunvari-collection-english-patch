import sys,re
D={0x1e:' ',0x54:"'",0x56:'"',0x57:',',0x59:'.',0x49:'!',0x5b:'?',0x51:':',0x3a:'-',0x61:'+',0x62:'-',0xfe:'/',0xff:'|'}
D.update({i:chr(65+i) for i in range(26)});D.update({32+i:chr(97+i) for i in range(26)});D.update({0xa0+i:str(i) for i in range(10)})
def dec(b):return ''.join(D.get(v,'<%x>'%v) for v in b)
