import paho.mqtt.client as mqtt
import time, os
import json


script_aircool = False


def on_disconnect(client, userdata, rc):
    if rc != 0:
        print("Unexpected MQTT disconnection. Will auto-reconnect")


def on_connect(client, userdata, flags, rc):
    if rc==0: 
        client.connected_flag=True #set flag print("conectado OK") else: print("No conectado, codigo retornado=",rc)
        print("MQTT connected")


def on_message(client, userdata, message):
    try:
        # print ("Message received: "  + str(message.payload))
        msj = json.loads(message.payload.decode('utf-8'))
    except:
        print ("Message parse error: "  + str(message.payload))

    init_actions(msj)

def cooldown_actions():
    pass

def init_actions(msj):
    global script_aircool
    if script_aircool == False:
        if msj['Company_Power'] > -10 and msj['Solar_Power'] > msj['Active_Power'] and msj['Battery'] > 90:
            # activamos el script aircool.py
            # os.system("python /home/pi/huawei_inversor/aircool.py On")
            # avisamos por telegram
            os.system("""python /home/pi/huawei_inversor/send_message.py '
                Reporte aire activado
                Consumo externo: {}
                Electricidad generada: {}
                Gasto: {}
                Nivel bateria: {}'""".format(msj['Company_Power'],
                msj['Solar_Power'],msj['Active_Power'], msj['Battery']))
            script_aircool = True
    os.system("""python /home/pi/huawei_inversor/send_message.py '
                Reporte aire activado
                Consumo externo: {}
                Electricidad generada: {}
                Gasto: {}
                Nivel bateria: {}'""".format(msj['Company_Power'],
                msj['Solar_Power'],msj['Active_Power'], msj['Battery']))
    if script_aircool == True:
        if msj['Company_Power'] < -10 or msj['Solar_Power'] < msj['Active_Power'] or msj['Battery'] <= 90:
            # activamos el script aircool.py
            # os.system("python /home/pi/huawei_inversor/aircool.py Off")
            # avisamos por telegram
            os.system("""python /home/pi/huawei_inversor/send_message.py '
                Reporte aire desactivado
                Consumo externo: {}
                Electricidad generada: {}
                Gasto: {}
                Nivel bateria: {}'""".format(msj['Company_Power'],
                msj['Solar_Power'],msj['Active_Power'], msj['Battery']))
            script_aircool = False


mqtt.Client.connected_flag=False#create flag in class
#poner a continuacion la IP de la raspberry
broker_url = "192.168.5.233"
broker_port = 1883

clientMQTT = mqtt.Client()
clientMQTT.on_connect=on_connect #bind call back function
clientMQTT.on_disconnect = on_disconnect

#Some Executable Code Here
print("Connecting to broker ",broker_url)
clientMQTT.username_pw_set(username="",password="")
clientMQTT.connect(broker_url, broker_port) #connect to broker

clientMQTT.subscribe("emon/NodeHuawei/")
clientMQTT.on_message= on_message
clientMQTT.loop_forever()

# Create a loop with days of weeks


