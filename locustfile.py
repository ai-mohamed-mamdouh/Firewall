import json
import random

from locust import HttpUser, between, task

with open("test_samples.json") as file:
    records = json.load(file)


class FirewallUser(HttpUser):

    host = "http://127.0.0.1:8000"

    wait_time = between(0.1, 0.5)

    @task
    def send_connection(self):

        payload = random.choice(records)

        self.client.post("/predict", json=payload)