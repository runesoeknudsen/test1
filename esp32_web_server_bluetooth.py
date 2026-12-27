import network
import bluetooth
import uasyncio as asyncio
from machine import Pin
from umqtt.simple import MQTTClient
from microWebSrv import MicroWebSrv

# Configure the ESP32 as a Wi-Fi station and an access point
def setup_wifi():
    ap = network.WLAN(network.AP_IF)
    ap.active(True)
    ap.config(essid='ESP32-AP', password='password123')
    while not ap.active():
        pass
    print('Access Point IP:', ap.ifconfig()[0])

    sta = network.WLAN(network.STA_IF)
    sta.active(True)
    sta.connect('your_wifi_ssid', 'your_wifi_password')
    while not sta.isconnected():
        pass
    print('Station IP:', sta.ifconfig()[0])

# Implement Bluetooth scanning
def scan_bluetooth():
    ble = bluetooth.BLE()
    ble.active(True)
    ble.irq(lambda event, data: print("Bluetooth event:", event, data))
    devices = []
    while True:
        ble.gap_scan(10000, 10000, 10000)  # Scan for 10 seconds
        for dev in ble.get_advertisements():
            devices.append(dev)
        yield devices

# Combine Bluetooth and Web Server Functionality
async def web_server_task():
    @MicroWebSrv.route('/')
    def index(httpClient, httpReq):
        content = "<html><head><title>Bluetooth Devices</title></head><body>"
        content += "<h1>Available Bluetooth Devices</h1>"
        content += "<ul>"
        for dev in devices:
            content += f"<li>{dev}</li>"
        content += "</ul>"
        content += "</body></html>"
        httpClient.send_response(content)

    srv = MicroWebSrv()
    srv.start(threaded=True)

async def bluetooth_task():
    global devices
    devices = []
    async for dev_list in scan_bluetooth():
        devices = dev_list

# Ensure Security and Testing
def main():
    setup_wifi()
    asyncio.create_task(web_server_task())
    asyncio.create_task(bluetooth_task())
    asyncio.run()

if __name__ == "__main__":
    main()


This code sets up an ESP32 as both a Wi-Fi access point and a station, implements a simple HTTP server using the MicroWebSrv library, scans for Bluetooth devices, and displays them on a web page. The Bluetooth scanning and web server tasks are run concurrently using asyncio to ensure smooth multitasking.