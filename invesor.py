#!/usr/bin/python
#Script para conectar como cliente MODBUS-TCP a inversor Huawei y publicar los valores en MQTT
#By JJOsuna. marzo 2020. Basado en script de Pedestre.
# String 2. enero 2021
#Angel ea4gkq julio 2021. Verifica si el socket esta abierto antes de lanzar la peticion modbus

from pymodbus.constants import Defaults
from pymodbus.client.sync import ModbusTcpClient as ModbusClient
import subprocess
import json
import time
import pdb
import os
import paho.mqtt.client as mqtt
unit_id=1
report = False
Defaults.Timeout = 1

def leerDetalles(ip_inverter):
    global report
    #intervalo de actualizacion en segundos
    medidas_por_minuto = 4
    tiempo_espera = (60/medidas_por_minuto)
    client = ModbusClient(ip_inverter, port=502, unit_id=unit_id)
    client.connect()
    if client.connect():
        time.sleep(1)
        cont=1
        while True:
            try:
                if(client.is_socket_open()):
                    print("socket abierto")
                    inversor = leerDelInversor(client)
                    time.sleep(1)
                else:
                    print("socket cerrado.")
                    client.close()
                    client = ModbusClient(ip_inverter, port=502, unit_id=unit_id)
                    client.connect()
                    time.sleep(1)
            except:
                client.close()
                client = ModbusClient(ip_inverter, port=502, unit_id=unit_id)
                client.connect()
                time.sleep(1)
                print("ha fallado")
            if report == True:
                try:
                    clientMQTT.publish(topic="emon/NodeHuawei/", payload= json.dumps(inversor), qos=1, retain=False)
                    print(inversor)
                    print("Lectura hecha")
                except (IOError, OSError):                
                    print("ha fallado")

            time.sleep(tiempo_espera)    

    else:
        print("NO CONECTADO")



def modBusRead(signal_name, addr, quantity, dict, client, type, gain=1):
    rr = client.read_holding_registers(int(hex(addr), 16), int(hex(quantity), 16))
    
    if signal_name == "Active_Power":
        exported1=rr.registers[0]
        exported2=rr.registers[1]
        resutl=exported2-exported1
        print(exported1, exported2, resutl)
    elif signal_name == "Company_Power":
        exported1=rr.registers[0]
        exported2=rr.registers[1]
        resutl=exported2-exported1
    elif signal_name == "Battery_Status_charge":
        exported1=rr.registers[0]
        exported2=rr.registers[1]
        resutl=exported2-exported1
    elif quantity == 2:
        resutl = rr.registers[1]
    elif quantity == 1:
        resutl = rr.registers[0]
        
    dict[signal_name] = (resutl/gain)



def leerDelInversor(client):
    global report
    try:

        data_inversor = {}


        # ########## Inversor ##########

        # Leer la potencia Activa (Total energia KW)
        modBusRead("Active_Power",32080,2,data_inversor,client,"I32",1)

        # Leer la pocencia digirida a la electrica (+), consumida de la electrica (-) W
        modBusRead("Company_Power",37113,2,data_inversor,client,"I32",1)

        # Energia del dia generada ("KWh")
        modBusRead("Dialy_Energy",32114,2,data_inversor,client,"U32",100)

        # Energia del dia acumulada ("KW")
        modBusRead("Dialy_Energy_accumulated",32106,2,data_inversor,client,"U32",100)

        # Temperatura inversor
        modBusRead("Inversor_Temp",32087,1,data_inversor,client,"I16",10)

        # Eficiencia inversor
        modBusRead("Inversor_Eff",32086,1,data_inversor,client,"U16",100)



        # ########## PV ##########

        # Leer la potencia Solar actual
        modBusRead("Solar_Power",32064,2,data_inversor,client,"I32",1)

        # Lectura voltaje de Strings
        for i in range(1,2):

            pv_id = str("PV" + str(i) + "_Voltage")
            pv_addr = 32014 +2*i
            modBusRead(pv_id,pv_addr,1,data_inversor,client,"I16",10)

        # Lectura corrientes de Strings
        for i in range(1,2):
            pv_id = str("PV" + str(i) + "_Current")
            pv_addr = 32015 +2*i
            modBusRead(pv_id,pv_addr,1,data_inversor,client,"I16",100)

        # Pico de produccion (KW)
        modBusRead("PV_peak",32078,2,data_inversor,client,"I32",1000)



        # ########## Battery ##########

        # Estado bateria (0: offline, 1: standby, 2: running, 3: fault, 4: sleep mode)
        modBusRead("Battery_Status",37000,1,data_inversor,client,"UINT16",1)

        # Estado bateria (+ Cargando, - descargando)
        modBusRead("Battery_Status_charge",37001,2,data_inversor,client,"INT32",1)

        # Voltage bateria
        modBusRead("Battery_Voltage",37003,1,data_inversor,client,"INT16",10)

        # % bateria
        modBusRead("Battery",37004,1,data_inversor,client,"INT16",10)

        # Temperatura bateria
        modBusRead("Battery_Temp",37022,1,data_inversor,client,"INT16",10)

        report = True
        return data_inversor
    except:
        report = False
        print("falla  la lectura")
        return 0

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
    print("In wait loop")
    time.sleep(1)
print("in Main Loop")

#poner la IP del inversor
leerDetalles("192.168.5.192")

clientMQTT.loop_stop()

