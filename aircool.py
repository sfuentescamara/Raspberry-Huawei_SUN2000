import subprocess
import json
import time
import pdb
import os, sys
import paho.mqtt.client as mqtt

def on_disconnect(client, userdata, rc):
    if rc != 0:
        print("Unexpected MQTT disconnection. Will auto-reconnect")


def on_connect(client, userdata, flags, rc):
    if rc==0: 
        client.connected_flag=True #set flag print("conectado OK") else: print("No conectado, codigo retornado=",rc)
        print("MQTT connected")


mqtt.Client.connected_flag=False#create flag in class
#poner a continuacion la IP de la raspberry
broker_url = "192.168.5.233"
broker_port = 1883

clientMQTT = mqtt.Client()
clientMQTT.on_connect=on_connect #bind call back function
clientMQTT.on_disconnect = on_disconnect
clientMQTT.loop_start()
#Some Executable Code Here
print("Connecting to broker ",broker_url)
clientMQTT.username_pw_set(username="",password="")
clientMQTT.connect(broker_url, broker_port) #connect to broker
while not clientMQTT.connected_flag: #wait in loop
    time.sleep(1)


if(sys.argv[1] == 'On'):
    # enceder aire
    aircool = {"Protocol":"COOLIX","Bits":24,"Data":"0xB2BF9C","DataLSB":"0x4DFD39","Repeat":0,"IRHVAC":{"Vendor":"COOLIX","Model":-1,"Power":"On","Mode":"Heat","Celsius":"On","FanSpeed":"Auto","SwingV":"Off","SwingH":"Off","Quiet":"Off","Turbo":"Off","Econo":"Off","Light":"Off","Filter":"Off","Clean":"Off","Beep":"Off","Sleep":-1}}
    clientMQTT.publish(topic="cmnd/tasmota/IRSend", payload=json.dumps(aircool) ,qos=1, retain=False)
elif(sys.argv[1] == 'Off'):
    # apagar aire
    aircool = {"Protocol":"COOLIX","Bits":24,"Data":"0xB27BE0","DataLSB":"0x4DDE07","Repeat":0,"IRHVAC":{"Vendor":"COOLIX","Model":-1,"Power":"Off","Mode":"Off","Celsius":"On","Temp":0.0,"FanSpeed":"UNKNOWN","SwingV":"Off","SwingH":"Off","Quiet":"Off","Turbo":"Off","Econo":"Off","Light":"Off","Filter":"Off","Clean":"Off","Beep":"Off","Sleep":-1}}
    clientMQTT.publish(topic="cmnd/tasmota/IRSend", payload=json.dumps(aircool) ,qos=1, retain=False)



