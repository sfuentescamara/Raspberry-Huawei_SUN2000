import os, sys

TOKEN=""
ID1=""
ID2=""
URL="https://api.telegram.org/bot{}/sendMessage".format(TOKEN)

if(len(sys.argv) > 1):
    input = sys.argv[1]
else:
    input = 'Cunco iniciado'

MENSAJE=str(input)


os.system('curl -s -X POST {} -d chat_id={} -d text="{}"'.format(URL, ID1, MENSAJE))
os.system('curl -s -X POST {} -d chat_id={} -d text="{}"'.format(URL, ID2, MENSAJE))
