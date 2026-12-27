import network
import bluetooth
import urequests
import ujson
from machine import Pin
import time

# Wi-Fi configuration
SSID = "your_wifi_ssid"
PASSWORD = "your_wifi_password"

# Bluetooth configuration
BT_DEVICE_LIST = []

# Set up Wi-Fi connection
def connect_wifi():
    sta_if = network.WLAN(network.STA_IF)
    if not sta_if.isconnected():
        print('Connecting to network...')
        sta_if.active(True)
        sta_if.connect(SSID, PASSWORD)
        while not sta_if.isconnected():
            pass
    print('Network config:', sta_if.ifconfig())

# Initialize Bluetooth scanner
def scan_bluetooth():
    global BT_DEVICE_LIST
    BT_DEVICE_LIST = []
    ble = bluetooth.BLE()
    ble.active(True)
    print("Scanning for Bluetooth devices...")
    devices = ble.scan(10)  # Scan for 10 seconds
    for device in devices:
        BT_DEVICE_LIST.append({
            "name": device.name,
            "address": device.addr
        })
    print("Bluetooth devices found:", BT_DEVICE_LIST)

# Create a simple web server
def web_server():
    from machine import Pin
    from network import WLAN
    import socket

    connect_wifi()
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(('', 80))
    s.listen(5)
    print('Web server started on port 80')

    while True:
        conn, addr = s.accept()
        print('Got a connection from %s' % str(addr))
        request = conn.recv(1024)
        request = str(request)
        print('Content = %s' % request)

        scan_bluetooth()

        response = """
        HTTP/1.1 200 OK
        Content-Type: text/html

        <html>
        <head>
            <title>ESP32 Bluetooth Devices</title>
            <script>
                function updateDevices() {
                    fetch('/devices')
                        .then(response => response.json())
                        .then(data => {
                            let deviceList = document.getElementById('deviceList');
                            deviceList.innerHTML = '';
                            data.forEach(device => {
                                let li = document.createElement('li');
                                li.textContent = `Name: ${device.name}, Address: ${device.address}`;
                                deviceList.appendChild(li);
                            });
                        });
                }
                setInterval(updateDevices, 5000); // Update every 5 seconds
            </script>
        </head>
        <body>
            <h1>Available Bluetooth Devices</h1>
            <ul id="deviceList">
                <!-- Devices will be listed here -->
            </ul>
        </body>
        </html>
        """

        conn.send(response)
        conn.close()

# Handle dynamic updates and requests
def handle_requests():
    from machine import Pin
    from network import WLAN
    import socket

    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(('', 80))
    s.listen(5)
    print('Request handler started on port 80')

    while True:
        conn, addr = s.accept()
        print('Got a connection from %s' % str(addr))
        request = conn.recv(1024)
        request = str(request)
        print('Content = %s' % request)

        if '/devices' in request:
            scan_bluetooth()
            response = ujson.dumps(BT_DEVICE_LIST)
            conn.send('HTTP/1.1 200 OK\nContent-Type: application/json\n\n' + response)
        else:
            response = "HTTP/1.1 404 Not Found\n\n"
            conn.send(response)

        conn.close()

# Error handling and feedback
def error_handling():
    try:
        connect_wifi()
        web_server()
    except Exception as e:
        print("An error occurred:", e)
        # Implement additional error handling and feedback mechanisms here

# Testing and optimization
def test_components():
    connect_wifi()
    scan_bluetooth()
    web_server()
    handle_requests()

# Main function
def main():
    error_handling()
    test_components()

if __name__ == "__main__":
    main()


This code provides a basic implementation of an ESP32 program that acts as a web server and displays available Bluetooth devices. It includes functions for setting up the Wi-Fi connection, scanning for Bluetooth devices, creating a web server, handling dynamic updates and requests, and error handling. The web page is updated dynamically using JavaScript to fetch the device list from the ESP32 without reloading.