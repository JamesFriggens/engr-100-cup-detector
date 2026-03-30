import serial
import time

cup_radius =  0.046 #meters
cup_translation_height = 0.0585 #meters
cup_detected = False
arduino = serial.Serial(port='COM4', baudrate='9600', timeout=.1)

def send_coordinates(x,y):
  message = f"{x},{y}\n"
  arduino.write(bytes(message, 'utf-8'))
  time.sleep(0.05)

def translate_cup_center(x,y):

  return 


while True:
  if(cup_detected):
    send_coordinates()