import os
from typing import Any, Dict

import paho.mqtt.client as mqtt

BROKER = os.getenv("MQTT_BROKER", "localhost")
PORT = int(os.getenv("MQTT_PORT", 1883))
TOPIC = os.getenv("MQTT_TOPIC", "lorawan/sensors/soil")


def on_connect(client: mqtt.Client, userdata: Any, flags: Dict[str, Any], rc: int) -> None:
    print(f"Connected with result code {rc}")
    client.subscribe(TOPIC)


def on_message(client: mqtt.Client, userdata: Any, msg: mqtt.MQTTMessage) -> None:
    try:
        payload = msg.payload.decode()
        print(f"Received message from {msg.topic}: {payload}")
        # If payload is JSON, you can parse and handle it
        # TODO: push to DB or inference pipeline
    except Exception as e:
        print(f"Error processing message: {e}")


def run_blocking_loop() -> None:
    client = mqtt.Client()
    client.on_connect = on_connect
    client.on_message = on_message

    client.connect(BROKER, PORT, 60)
    client.loop_forever()
