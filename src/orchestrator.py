# orchestrator.py — Runs all modules in parallel threads
import threading
import time
import argparse
from src.utils.logger   import get_logger
from src.utils.event_bus import bus

logger = get_logger("Orchestrator")


class Orchestrator:
    def __init__(self, mode: str = "all"):
        self.mode    = mode
        self.threads = []
        self._stop   = threading.Event()
        logger.info(f"Orchestrator starting in mode: [{mode.upper()}]")

    # ------------------------------------------------------------------
    # Module runners (each runs in its own thread)
    # ------------------------------------------------------------------
    def _run_voice(self):
        from src.voice.pipeline import VoicePipeline
        try:
            pipeline = VoicePipeline()

            # Publish voice events to bus
            original_run_once = pipeline.run_once
            def instrumented_run_once():
                result = original_run_once()
                bus.publish("voice_event", {
                    "status": "active" if result else "stopped"
                })
                return result

            pipeline.run_once = instrumented_run_once
            pipeline.run()
        except Exception as e:
            logger.error(f"Voice module error: {e}")

    def _run_sound(self):
        from src.sound import EchoSee
        try:
            echosee = EchoSee()

            def on_sound(result):
                bus.publish("sound_event", result)
                Dashboard.last_sound = result      # update dashboard

            echosee.run(callback=on_sound)
        except Exception as e:
            logger.error(f"Sound module error: {e}")

    def _run_lip(self):
        from src.lipreading.lip_reader import LipReader
        try:
            reader = LipReader()

            def on_lip_state(result):
                bus.publish("lip_event", {
                    "state"  : result["state"],
                    "caption": result["caption"],
                    "mar"    : result["mar"]
                })

            # Patch process_frame to also publish events
            original_process = reader.process_frame
            def instrumented_process(frame):
                result = original_process(frame)
                on_lip_state(result)
                return result
            reader.process_frame = instrumented_process

            reader.run(camera_index=0)
        except Exception as e:
            logger.error(f"Lip module error: {e}")

    # ------------------------------------------------------------------
    # Thread management
    # ------------------------------------------------------------------
    def _start_thread(self, target, name: str):
        t = threading.Thread(target=target, name=name, daemon=True)
        t.start()
        self.threads.append(t)
        logger.info(f"Thread started: {name}")
        return t

    def run(self):
        Dashboard.print_banner(self.mode)

        if self.mode in ("voice", "all"):
            self._start_thread(self._run_voice, "VoiceThread")
            time.sleep(1)   # let Whisper load before other threads start

        if self.mode in ("sound", "all"):
            self._start_thread(self._run_sound, "SoundThread")

        if self.mode in ("lip", "all"):
            self._start_thread(self._run_lip, "LipThread")

        if self.mode == "all":
            self._start_thread(Dashboard.run_console, "DashboardThread")

        # Keep main thread alive
        try:
            while any(t.is_alive() for t in self.threads):
                time.sleep(0.5)
        except KeyboardInterrupt:
            logger.info("Shutting down EchoSee...")
            self._stop.set()


# ------------------------------------------------------------------
# Console Dashboard
# ------------------------------------------------------------------
class Dashboard:
    last_sound = {}
    last_lip   = {}
    start_time = time.time()

    @staticmethod
    def print_banner(mode: str):
        print("\n" + "="*55)
        print("  ███████╗ ██████╗██╗  ██╗ ██████╗ ███████╗███████╗")
        print("  ██╔════╝██╔════╝██║  ██║██╔═══██╗██╔════╝██╔════╝")
        print("  █████╗  ██║     ███████║██║   ██║███████╗█████╗  ")
        print("  ██╔══╝  ██║     ██╔══██║██║   ██║╚════██║██╔══╝  ")
        print("  ███████╗╚██████╗██║  ██║╚██████╔╝███████║███████╗")
        print("  ╚══════╝ ╚═════╝╚═╝  ╚═╝ ╚═════╝ ╚══════╝╚══════╝")
        print(f"\n  Mode : {mode.upper()}")
        print(f"  Time : {time.strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*55 + "\n")

    @staticmethod
    def run_console():
        """Print live dashboard every 5 seconds."""
        # Subscribe to events
        def on_sound(e):
            Dashboard.last_sound = e
        def on_lip(e):
            Dashboard.last_lip = e

        bus.subscribe("sound_event", on_sound)
        bus.subscribe("lip_event",   on_lip)

        while True:
            time.sleep(5)
            uptime = int(time.time() - Dashboard.start_time)
            sound  = Dashboard.last_sound
            lip    = Dashboard.last_lip

            print("\n" + "─"*50)
            print(f"  ECHOSEE DASHBOARD  |  uptime: {uptime}s")
            print("─"*50)

            if sound:
                print(f"  🔊 Sound   : {sound.get('event','—').upper():<10} "
                      f"from {sound.get('direction','—'):<12} "
                      f"conf={sound.get('confidence',0):.2f}")
            else:
                print("  🔊 Sound   : listening...")

            if lip:
                print(f"  👄 Lip     : {lip.get('state','—'):<12} "
                      f"MAR={lip.get('mar',0):.3f}  "
                      f"{lip.get('caption','')}")
            else:
                print("  👄 Lip     : camera initializing...")

            voice_events = bus.get_history("voice_event")
            print(f"  🎙️  Voice   : {len(voice_events)} interactions logged")
            print("─"*50)