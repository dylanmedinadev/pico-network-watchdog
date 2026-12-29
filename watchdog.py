import network, socket
import secrets
from time import sleep, localtime, ticks_ms, ticks_diff
from machine import Pin

wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(secrets.WIFI_NAME, secrets.WIFI_PASSWORD)
while not wlan.isconnected():
    sleep(1)

router = wlan.ipconfig("gw4")
led = Pin("LED", Pin.OUT)
devices = {"Router": router, "Phone": secrets.PHONE_IP}
last, misses, events = {}, {}, []

def is_online(ip):
    s = socket.socket()
    s.settimeout(3)
    try:
        s.connect((ip, 80))
        return True
    except OSError as e:
        return e.errno in (104, 111)
    finally:
        s.close()

def check():
    for name, ip in devices.items():
        misses[name] = 0 if is_online(ip) else misses.get(name, 0) + 1
        if 0 < misses[name] < 3:
            continue
        online = misses[name] == 0
        if online != last.get(name):
            t = localtime()
            entry = "{:02d}:{:02d} {} {}".format(t[3], t[4], name, "ONLINE" if online else "OFFLINE")
            print(entry)
            with open("watchdog.txt", "a") as f:
                f.write(entry + "\n")
            events.append(entry)
            if len(events) > 5:
                events.pop(0)
            last[name] = online
    led.value(False in last.values())

def page():
    html = "<meta http-equiv='refresh' content='10'>"
    html += "<meta name='viewport' content='width=device-width'>"
    html += "<h2>Network Watchdog</h2>"
    for name in devices:
        status = {True: "ONLINE", False: "OFFLINE"}.get(last.get(name), "CHECKING")
        html += "<p><b>{}:</b> {}</p>".format(name, status)
    html += "<h3>Recent events</h3>"
    for entry in reversed(events):
        html += "<p>{}</p>".format(entry)
    return html

server = socket.socket()
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(("0.0.0.0", 80))
server.listen(1)
server.settimeout(1)
print("Dashboard: http://" + wlan.ipconfig("addr4")[0])

last_check = None
while True:
    if last_check is None or ticks_diff(ticks_ms(), last_check) > 10000:
        check()
        last_check = ticks_ms()
    try:
        client, addr = server.accept()
    except OSError:
        continue
    try:
        client.settimeout(3)
        client.recv(1024)
        client.write("HTTP/1.0 200 OK\r\nContent-Type: text/html\r\n\r\n" + page())
    except OSError:
        pass
    finally:
        client.close()
