import os
import json
import paho.mqtt.client as mqtt

BROKER = os.getenv("MQTT_BROKER", "localhost")
PORT = int(os.getenv("MQTT_PORT", 1883))
TOPIC = os.getenv("MQTT_TOPIC", "lorawan/sensors/soil")


def on_connect(client, userdata, flags, rc):
    print(f"Connected with result code {rc}")
    client.subscribe(TOPIC)


def on_message(client, userdata, msg):
    try:
        payload = msg.payload.decode()
        print(f"Received message from {msg.topic}: {payload}")
        # If payload is JSON, you can parse and handle it
        data = json.loads(payload)
        # TODO: push to DB or inference pipeline
    except Exception as e:
        print(f"Error processing message: {e}")


def run_blocking_loop():
    client = mqtt.Client()
    client.on_connect = on_connect
    client.on_message = on_message

    client.connect(BROKER, PORT, 60)
    client.loop_forever()
