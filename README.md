# Pico 2 W Network Watchdog

A MicroPython monitor that checks whether devices on my home network are reachable.

## Features
- Checks each device every 10 seconds with a TCP connection attempt
- Lights the onboard LED when a device is unreachable
- Logs status changes with timestamps to watchdog.txt
- Marks a device offline only after 3 missed checks
- Web dashboard showing device status and recent events

## How to run
1. Open watchdog.py in Thonny.
2. Save a secrets.py file on the Pico containing WIFI_NAME, WIFI_PASSWORD and PHONE_IP.
3. Click Run.

## Skills demonstrated
- Monitored network devices using TCP sockets
- Interpreted connection errors to tell a refused connection from no response
- Built an LED alert and timestamped logging of status changes
- Tested detection by disconnecting my phone from Wi-Fi
- Reduced false alarms by requiring repeated failed checks
- Built a web dashboard served from the Pico to monitor devices from my phone

## Limitations
Sleeping or firewalled devices may show as offline even when they're on.
