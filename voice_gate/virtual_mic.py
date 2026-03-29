import platform
import subprocess
import shutil
import sounddevice as sd
from voice_gate.config import VIRTUAL_SINK_NAME, VIRTUAL_SINK_DESC

SYSTEM = platform.system()


class VirtualMic:
    def __init__(self):
        self.module_id: int | None = None

        if SYSTEM == "Linux":
            if not shutil.which("pactl"):
                raise RuntimeError(
                    "pactl not found. Install pulseaudio-utils or pipewire-pulse."
                )
        elif SYSTEM == "Windows":
            pass
        else:
            raise RuntimeError(f"Unsupported platform: {SYSTEM}")

    def create(self):
        if SYSTEM == "Linux":
            result = subprocess.run(
                [
                    "pactl",
                    "load-module",
                    "module-null-sink",
                    f"sink_name={VIRTUAL_SINK_NAME}",
                    f"sink_properties=device.description={VIRTUAL_SINK_DESC}",
                    "rate=16000",
                    "channels=1",
                    "format=float32le",
                ],
                capture_output=True,
                text=True,
            )
            if result.returncode != 0:
                raise RuntimeError(f"Failed to create virtual sink: {result.stderr}")
            self.module_id = int(result.stdout.strip())
        elif SYSTEM == "Windows":
            self._verify_virtual_cable()

    def destroy(self):
        if SYSTEM == "Linux" and self.module_id is not None:
            subprocess.run(
                ["pactl", "unload-module", str(self.module_id)],
                capture_output=True,
            )
            self.module_id = None

    def _verify_virtual_cable(self):
        devices = sd.query_devices()
        for dev in devices:
            if "CABLE Input" in dev["name"] and dev["max_output_channels"] > 0:
                return
        raise RuntimeError(
            "VB-Audio Virtual Cable not found.\n"
            "Download and install from: https://vb-audio.com/Cable/\n"
            "Then restart this program."
        )

    def find_output_device(self) -> int:
        devices = sd.query_devices()

        if SYSTEM == "Linux":
            search_name = VIRTUAL_SINK_NAME
        else:
            search_name = "CABLE Input"

        for i, dev in enumerate(devices):
            if search_name in dev["name"] and dev["max_output_channels"] > 0:
                return i

        if SYSTEM == "Windows":
            raise RuntimeError(
                "VB-Audio Virtual Cable not found.\n"
                "Download from: https://vb-audio.com/Cable/"
            )
        raise RuntimeError(
            f"Virtual sink '{VIRTUAL_SINK_NAME}' not found in audio devices."
        )

    def __enter__(self):
        self.create()
        return self

    def __exit__(self, *args):
        self.destroy()
