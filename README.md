# Rideau Canal Skateway – IoT Sensor Simulation  
CST8916 – Remote Data and Real-time Applications  
Sensor Simulation Repository
- Sandra Rochelle Nyabeng Mineme



## 1.Overview

This repository contains the **IoT sensor simulator** used for the Rideau Canal real-time monitoring system.  
The script simulates **three IoT devices** located at:

- Dow’s Lake  
- Fifth Avenue  
- NAC  

Every **10 seconds**, each simulated device sends a telemetry JSON payload containing:

- Ice thickness (cm)  
- Surface temperature (°C)  
- Snow accumulation (cm)  
- External temperature (°C)  
- Timestamp (UTC)  

All data is sent to **Azure IoT Hub** through device connection strings.

This simulator is required for testing the real-time pipeline and generating enough data for Stream Analytics, Cosmos DB, and Blob Storage.

The system processes real-time telemetry through a continuous pipeline, where Azure IoT Hub receives sensor messages, Stream Analytics aggregates and evaluates the data, Cosmos DB stores the processed results for fast retrieval, Blob Storage archives raw events for long-term retention, and the Web Dashboard visualizes the latest conditions and trends for end users.



## Technologies Used

The simulator is implemented in Python and uses the Azure IoT Device SDK to securely send telemetry messages to Azure IoT Hub. The `python-dotenv` library is used to load device connection strings from a local `.env` file, ensuring credentials remain outside the source code. Together with randomized sensor data generation and timed message loops, these tools enable a continuous and realistic simulation of ice-monitoring readings for the real-time analytics pipeline.


<br>

## 2.Prerequisites


Before running this simulator, you must have:

1. **Azure IoT Hub**
   - An IoT Hub created in your Azure subscription.
   - Access to the Azure Portal.

2. **Three registered IoT devices** in IoT Hub:
   - `device-dows-lake`
   - `device-fifth-avenue`
   - `device-nac`

3. **Device Connection Strings** for each device
   - Found in:  In the Azure Portal, the device connection string is found under IoT Hub → Devices → select the device → **Connection string (primary key)**.


4. **Local environment**

A local environment with Python 3.10+ and `pip` is required, along with an active internet connection to allow the simulator to send telemetry to Azure.
<br>

## 3.Installation

Clone the repository:

```bash
git clone https://github.com/sandra-rochelle-nyabeng-mineme/rideau-canal-sensor-simulation.git 
cd rideau-canal-sensor-simulation
```

Install the Python dependencies:

```bash
pip install -r requirements.txt
```

If you are using a virtual environment:
```bash
python -m venv venv
source venv/bin/activate   # Linux/macOS
venv\Scripts\activate      # Windows
```
```bash
pip install -r requirements.txt
```
<br>

## 4.Configuration (.env)

Create a .env file at the root of the repository based on .env.example:
```env
IOTHUB_DEVICE_CONNSTR_DOWS=HostName=...;DeviceId=device-dows-lake;SharedAccessKey=...
IOTHUB_DEVICE_CONNSTR_FIFTH=HostName=...;DeviceId=device-fifth-avenue;SharedAccessKey=...
IOTHUB_DEVICE_CONNSTR_NAC=HostName=...;DeviceId=device-nac;SharedAccessKey=...

# Interval in seconds between messages for each device
SEND_INTERVAL_SECONDS=10
```

Make sure:

- Each connection string matches exactly the one shown in the Azure Portal for the corresponding device.
- Devices are enabled in the IoT Hub.

Do not commit your .env file. It should be ignored via .gitignore.

## 5.Usage

Start the simulator:
```bash
python sensor_simulator.py
```

Expected console output:
```
Starting sensor simulation... Press Ctrl+C to stop.
Sent from Dows Lake: {...}
Sent from Fifth Avenue: {...}
Sent from NAC: {...}
...
```

You should now see:

- Incoming messages in Azure IoT Hub metrics.
- Stream Analytics job consuming data (if configured and running).

To stop the simulator, press:
```text
Ctrl + C
```

<br>

## 6.Code Structure
sensor_simulator.py

The script is typically organized as:

**1. Imports & Environment Setup**

- Imports Python stdlib + azure-iot-device + dotenv.
- Loads .env using load_dotenv().

**2.Device Configuration**

A list or dict defining:

- Device name (human-readable location)
- Device ID (matches IoT Hub device)
- Device connection string

**3.Client Creation**

For each device, an IoTHubDeviceClient instance is created using the device connection string.

**4.Sensor Data Generation**
Function that randomly generates:

- iceThickness: e.g. between 20.0 and 40.0 cm
- surfaceTemperature: e.g. between -10.0 and +1.0 °C
- snowAccumulation: e.g. between 0.0 and 10.0 cm
- externalTemperature: e.g. between -20.0 and +5.0 °C

**5.Message Payload Construction**
For each device, the script builds a JSON payload:
```json
{
  "deviceId": "device-dows-lake",
  "location": "Dows Lake",
  "iceThickness": 32.5,
  "surfaceTemperature": -5.2,
  "snowAccumulation": 3.1,
  "externalTemperature": -8.0,
  "timestamp": "2025-12-02T15:30:10Z"
}
```
**6.Main Loop**

- For each device client:

 - Generate sensor values
 - Serialize to JSON
 - Wrap in Message and send to IoT Hub
 - Wait SEND_INTERVAL_SECONDS
 - Repeat until user interrupts (Ctrl+C)

## 7.Sensor Data Format
**JSON Schema**

```json
{
  "deviceId": "string",
  "location": "string",
  "iceThickness": "number",
  "surfaceTemperature": "number",
  "snowAccumulation": "number",
  "externalTemperature": "number",
  "timestamp": "ISO8601 string"
}
```
Example Message
```json
{
  "deviceId": "device-fifth-avenue",
  "location": "Fifth Avenue",
  "iceThickness": 28.9,
  "surfaceTemperature": -3.1,
  "snowAccumulation": 2.5,
  "externalTemperature": -12.4,
  "timestamp": "2025-12-02T15:32:04Z"
}
```
This message format is consumed directly by Azure Stream Analytics and used for aggregation and safety status calculation.

<br>

## 8.Troubleshooting
### 1.Script runs but IoT Hub shows 0 messages

- Double-check .env connection strings:
 - Are they from the device (not IoT Hub policy)?
 - Are there no extra spaces or quotes?
- Ensure devices are enabled in IoT Hub.
- Check your internet connection.
- IoT Hub metrics may have a slight delay (1–2 minutes).

### 2.Only one or two devices send messages

- Maybe one of the connection strings in .env is missing or wrong.
- Ensure that all three environment variables are set:
 - IOTHUB_DEVICE_CONNSTR_DOWS
 - IOTHUB_DEVICE_CONNSTR_FIFTH
 - IOTHUB_DEVICE_CONNSTR_NAC

### 3.Python errors: ModuleNotFoundError

Run:
```bash
pip install -r requirements.txt
```

Or ensure your virtual environment is activated.

### 4.Stream Analytics not receiving data

- Make sure the SA job input is connected to the same IoT Hub.
- Check the consumer group used by SA.
- Start the simulator before or while the SA job is running.

### 5.Stopping the simulation

Press Ctrl + C in the terminal.
The script will stop sending messages and close gracefully.