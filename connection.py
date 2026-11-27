import os
from pathlib import Path
import requests
import time

import numpy as np
import numpy.typing as npt


class OT2Connection:
    def __init__(self, robot_ip: str) -> None:
        """Configure a connection to the OT-2 at robot_ip."""
        self.base_url = f"http://{robot_ip}:31950" # port from Opentrons docus
        self.headers = {"Opentrons-Version": "2"}

    def run(self, protocol: str) -> None:
        # Upload protocol
        """Upload and execute protocol source on the connected OT-2.
        Waits for completion and raises if execution does not succeed.
        """
        response = requests.post(
            f"{self.base_url}/protocols",
            headers=self.headers,
            files={"files": ("protocol.py", protocol)},
            timeout=60
        )
        response.raise_for_status()
        protocol_id = response.json()["data"]["id"]
        print("Protocol ID:", protocol_id)

        # Create run
        response = requests.post(
            f"{self.base_url}/runs",
            headers=self.headers,
            json={"data": {"protocolId": protocol_id}},
            timeout=60
        )
        response.raise_for_status()
        run_id = response.json()["data"]["id"]
        print("Run ID:", run_id)

        # Start run
        response = requests.post(
            f"{self.base_url}/runs/{run_id}/actions",
            headers=self.headers,
            json={"data": {"actionType": "play"}},
            timeout=60
        )
        response.raise_for_status()

        # Monitor execution
        while True:
            response = requests.get(
                f"{self.base_url}/runs/{run_id}",
                headers=self.headers,
                timeout=30
            )
            response.raise_for_status()

            data = response.json()["data"]
            status = data["status"]

            if status in ("succeeded", "failed", "stopped"):
                print("Final status:", status)
                print("Errors:", data.get("errors"))
                break

            time.sleep(1)

        # Inspect executed commands
        response = requests.get(
            f"{self.base_url}/runs/{run_id}/commands",
            headers=self.headers,
            timeout=30
        )
        response.raise_for_status()

        for command in response.json()["data"]:
            print(
                command["commandType"],
                command["status"],
                command.get("error")
            )

        if status != "succeeded":
            raise RuntimeError(f"Protocol failed: {data.get('errors')}")

def compose_protocol_instance(
    bbox: npt.NDArray[np.float64],
    protocol_path: Path
) -> str:
    """Embed one bbox (or its cy, cx center) in mm as BBOX."""
    protocol = protocol_path.read_text()
    bbox_formatted = f"BBOX = {bbox.tolist()!r}"
    protocol_instance = bbox_formatted + f"\n{protocol}"
    return protocol_instance
