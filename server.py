#!/usr/bin/python3

from gpiozero import MCP3008
from gpiozero import Button
from pythonosc import osc_message_builder
from pythonosc import udp_client
from time import sleep, time
from luma.core.interface.serial import spi # type: ignore
from luma.lcd.device import st7567 # type: ignore
from luma.core.render import canvas # type: ignore
from gpiozero import RGBLED

#RGBLED
led = RGBLED(red=16, green=21,blue=12,active_high=False)
led.color = (1,0,0)

serial = spi(port=0, device=1, gpio_DC=24, gpio_RST=25,bus_speed_hz=8000000)
device =st7567(serial, width=128, height=64, rotate=0, contrast=0x3F)

#inputs
ecg = MCP3008(0)
pot1 = MCP3008(1)
pot2 = MCP3008(2)
buttonLeft = Button(4)
buttonRight = Button(20)


PDSampler_Switch = False
PD_Mode = 0


def playPDWave(w, mode):
    pd_sender_1.send_message('/play_wave',(float(w), int(mode)))
    sleep(ecg.value/2)

def playPDSampler(s):
    if s>0:
        pd_sender_2.send_message('/play_sample',float(s))

def TogglePDWave():
    global PD_Mode
    PD_Mode = (PD_Mode + 1) % 3    
    print(f"PDWave mode: {PD_Mode}")

def TogglePDSampler():
    global PDSampler_Switch
    if PDSampler_Switch == False:
        print("PDSampler is on")
        PDSampler_Switch = True
    else:
        print("PDSampler is off")
        PDSampler_Switch = False

#client
sender = udp_client.SimpleUDPClient('127.0.0.1',4560)
pd_sender_1 = udp_client.SimpleUDPClient('127.0.0.1',8000)
pd_sender_2 = udp_client.SimpleUDPClient('127.0.0.1',8008)


#Display-Variables
serial = spi(port=0, device=1, gpio_DC=24, gpio_RST=25,bus_speed_hz=8000000)
device =st7567(serial, width=128, height=64, rotate=0, contrast=0x0)

#Main Loop
while True:
    try:
        led.color = (1,0,0)
    except KeyboardInterrupt:
        led.color = (0,1,0)
    with canvas(device) as draw:
        draw.text((10,10,0,128),"Plant-Synth 01",fill=1)
        draw.text((10,30),"Wave Form: ",fill=1)
        if PD_Mode == 0:
            draw.text((80,30),"OFF",fill=1)
        elif PD_Mode == 1:
            draw.text((80,30),"SINE",fill=1)
        elif PD_Mode == 2:
            draw.text((80,30),"SAW",fill=1)
        if PDSampler_Switch == True:
            draw.text((10,50),"Sampler: ON",fill=1)
        else:
            draw.text((10,50),"Sampler: OFF",fill=1)


    potNote = pot1.value * 10
    potRythm = pot2.value
    buttonLeft.when_pressed = TogglePDWave
    buttonRight.when_pressed = TogglePDSampler
    if PD_Mode == 1:
        playPDWave(ecg.value * potNote, 1)
    elif PD_Mode == 2:
        playPDWave(ecg.value * potNote, 2)
    else:
        playPDWave(0,0)

    if PDSampler_Switch == True:
        playPDSampler(ecg.value * potRythm)
    else:
        playPDSampler(0)
    #nota = int(ecg.value * potNote)
    #ritmo = int(ecg.value * 10)
    #play_note(nota)
    #play_rythm(ritmo)
    #print("nota: " + str(nota))
    #print("ritmo: " + str(ritmo))
    #print(potNote)
