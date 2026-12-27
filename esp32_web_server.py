import network
import bluetooth
import urequests
from machine import Pin
import time
import uasyncio as asyncio

# Configuration
SSID = "your_wifi_ssid"
PASSWORD = "your_wifi_password"
BLUETOOTH_SCAN_INTERVAL = 5  # seconds

# Initialize Wi-Fi
def connect_wifi(ssid, password):
    sta_if = network.WLAN(network.STA_IF)
    if not sta_if.isconnected():
        print("Connecting to Wi-Fi...")
        sta_if.active(True)
        sta_if.connect(ssid, password)
        while not sta_if.isconnected():
            pass
    print("Connected to Wi-Fi:", sta_if.ifconfig())

# Initialize Bluetooth
def scan_bluetooth():
    print("Scanning for Bluetooth devices...")
    devices = bluetooth.BLE().scan(10)  # Scan for 10 seconds
    device_list = []
    for device in devices:
        device_list.append({
            "name": device.name,
            "mac": device.mac
        })
    return device_list

# Create a simple HTTP server
def serve_http():
    import socket
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(('', 80))
    s.listen(5)
    print("HTTP server started on port 80")

    while True:
        conn, addr = s.accept()
        print("Got a connection from %s" % str(addr))
        request = conn.recv(1024)
        request = str(request)
        print("Request: %s" % request)

        # Generate HTML content
        devices = scan_bluetooth()
        html_content = "<html><head><title>Bluetooth Devices</title></head><body>"
        html_content += "<h1>Available Bluetooth Devices</h1>"
        html_content += "<ul>"
        for device in devices:
            html_content += f"<li>{device['name']} - {device['mac']}</li>"
        html_content += "</ul></body></html>"

        response = "HTTP/1.1 200 OK\n"
        response += "Content-Type: text/html\n\n"
        response += html_content

        conn.send(response)
        conn.close()

# Main function
def main():
    connect_wifi(SSID, PASSWORD)
    asyncio.create_task(serve_http())
    while True:
        await asyncio.sleep(BLUETOOTH_SCAN_INTERVAL)

# Run the main function
if __name__ == "__main__":
    asyncio.run(main())


This code sets up an ESP32 to function as a web server that displays available Bluetooth devices. It connects to Wi-Fi, scans for Bluetooth devices, and serves an HTML page with the list of devices. The Bluetooth scanning is scheduled to run periodically, and the web server is managed using asynchronous tasks to ensure smooth operation.