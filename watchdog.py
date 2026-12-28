import network, socket
from time import sleep
from machine import Pin

wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect("YOUR_WIFI_PASSWORD", "YOUR_PASSWORD")
while not wlan.isconnected():
    sleep(1)

router = wlan.ipconfig("gw4")
led = Pin("LED", Pin.OUT)

devices = {"Router": router, "Phone": "PHONE_IP"}

def is_online(ip):
    s = socket.socket()
    s.settimeout(3)
    try:
        s.connect((ip, 80))
        return True
    except OSError as e:
        # a refusal still means the device answered
        return e.errno in (104, 111)
    finally:
        s.close()

from time import localtime

last = {}
misses = {}

while True:
    for name, ip in devices.items():
        if is_online(ip):
            misses[name] = 0
        else:
            misses[name] = misses.get(name, 0) + 1

        if 0 < misses[name] < 3:
            continue  # not sure yet

        online = misses[name] == 0
        if online != last.get(name):
            t = localtime()
            entry = "{:02d}:{:02d} {} {}".format(t[3], t[4], name, "ONLINE" if online else "OFFLINE")
            print(entry)
            with open("watchdog.txt", "a") as f:
                f.write(entry + "\n")
            last[name] = online

    led.value(False in last.values())
    sleep(10)
