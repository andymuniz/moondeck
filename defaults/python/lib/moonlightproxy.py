import contextlib

from collections.abc import Iterable
from typing import Optional, TypedDict, cast
from .logger import logger
from . import constants


VIBEPOLLO_ORDERING_PREFIXES = "\u200b\u200c"


def resolve_stream_app_name(requested_name: str, advertised_names: Iterable[str]) -> Optional[str]:
    """Return the host's raw app name while ignoring Vibepollo ordering prefixes."""
    names = list(dict.fromkeys(advertised_names))
    requested_casefold = requested_name.casefold()

    exact_matches = [name for name in names if name.casefold() == requested_casefold]
    if len(exact_matches) == 1:
        return exact_matches[0]
    if len(exact_matches) > 1:
        return None

    normalized_matches = [
        name
        for name in names
        if name.lstrip(VIBEPOLLO_ORDERING_PREFIXES).casefold() == requested_casefold
    ]
    if len(normalized_matches) == 1:
        return normalized_matches[0]

    return None


class ResolutionSize(TypedDict):
    width: int
    height: int


class ResolutionDimensions(TypedDict):
    size: Optional[ResolutionSize]
    bitrate: Optional[int]
    fps: Optional[int]
    hdr: Optional[bool]


class CommandLineOptions(TypedDict):
    audio: Optional[str]
    resolution: Optional[ResolutionDimensions]
    quit_after: Optional[bool]
    show_performance_stats: Optional[bool]
    enable_v_sync: Optional[bool]
    enable_frame_pacing: Optional[bool]
    video_codec: Optional[str]


class MoonlightProxy(contextlib.AbstractAsyncContextManager):

    flatpak_moonlight = "com.moonlight_stream.Moonlight"

    def __init__(self, exec_path: Optional[str]) -> None:
        # Lazy import to improve CLI performance
        import psutil
        from asyncio.subprocess import Process

        self.exec_path = exec_path
        self.process: Optional[Process] = None
        self.__proc: Optional[psutil.Process] = None

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return await self.terminate()
    
    async def get_apps(self, hostname: str) -> Optional[list[str]]:
        # Lazy import to improve CLI performance
        from . import utils
        import psutil

        assert self.process is None, "Another instance of Moonlight has been started already!"
        exec, args = self.__get_exec_with_args()

        args += ["list", hostname]
        logger.info(f"Executing: {exec} {' '.join(args)}")
        try:
            self.process = await utils.create_subprocess_exec(exec, *args, stderr_to_devnull=True)
            self.__proc = psutil.Process(self.process.pid)

            output, _ = await self.process.communicate()
            if self.process.returncode != 0:
                logger.warning(f"Moonlight app listing failed with exit code {self.process.returncode}.")
                return None

            apps = {app for app in output.decode(errors="replace").splitlines() if app}
            logger.info(f"Moonlight advertised apps: {sorted(apps)!r}")
            return sorted(apps)
        finally:
            self.process = None
            self.__proc = None

    async def resolve_host_app(self, hostname: str, requested_name: str) -> str:
        try:
            advertised_names = await self.get_apps(hostname)
        except Exception as error:
            logger.warning(f"Could not list Moonlight apps; using {requested_name!r}: {error}")
            return requested_name

        if advertised_names is None:
            logger.warning(f"Could not list Moonlight apps; using {requested_name!r}.")
            return requested_name

        resolved_name = resolve_stream_app_name(requested_name, advertised_names)
        if resolved_name is None:
            logger.warning(
                f"Could not uniquely resolve Moonlight app {requested_name!r}; using the requested name."
            )
            return requested_name

        if resolved_name != requested_name:
            logger.info(f"Resolved Moonlight app {requested_name!r} to advertised name {resolved_name!r}.")
        return resolved_name

    async def start(self, hostname: str, host_app: str, cmd_options: Optional[CommandLineOptions] = None):
        # Lazy import to improve CLI performance
        from . import utils
        import psutil
        
        assert self.process is None, "Another instance of Moonlight has been started already!"
        host_app = await self.resolve_host_app(hostname, host_app)
        exec, args = self.__get_exec_with_args()

        if cmd_options:
            if (audio := cmd_options["audio"]) is not None:
                args += ["--audio-config", audio]

            if (resolution := cmd_options["resolution"]) is not None:
                if resolution["size"]:
                    args += ["--resolution", f"{resolution['size']['width']}x{resolution['size']['height']}"]
                if resolution["fps"]:
                    args += ["--fps", f"{resolution['fps']}"]
                if resolution["hdr"] is not None:
                    args += ["--hdr" if resolution["hdr"] else "--no-hdr"]
                if resolution["bitrate"]:
                    args += ["--bitrate", f"{resolution['bitrate']}"]

            if (quit_after := cmd_options["quit_after"]) is not None:
                if quit_after:
                    args += ["--quit-after"]
                else:
                    args += ["--no-quit-after"]
            
            if (show_performance_stats := cmd_options["show_performance_stats"]) is not None:
                if show_performance_stats:
                    args += ["--performance-overlay"]
                else:
                    args += ["--no-performance-overlay"]

            if (enable_v_sync := cmd_options["enable_v_sync"]) is not None:
                if enable_v_sync:
                    args += ["--vsync"]
                else:
                    args += ["--no-vsync"]

            if (enable_frame_pacing := cmd_options["enable_frame_pacing"]) is not None:
                if enable_frame_pacing:
                    args += ["--frame-pacing"]
                else:
                    args += ["--no-frame-pacing"]
            
            if (video_codec := cmd_options["video_codec"]) is not None:
                args += ["--video-codec", video_codec]

        args += ["stream", hostname, host_app]

        logger.info(f"Executing Moonlight stream for app {host_app!r}: {exec} {' '.join(args)}")
        self.process = await utils.create_subprocess_exec(exec, *args)
        self.__proc = psutil.Process(self.process.pid)

    async def terminate(self):
        # Lazy import to improve CLI performance
        import asyncio
        from .utils import ps_signal

        if self.process is None:
            return

        assert self.__proc is not None
        try:
            logger.info("Trying to gracefully terminate Moonlight...")
            ps_signal(self.__proc, kill=False)
            try:
                await asyncio.wait_for(self.process.wait(), timeout=5.0)
                logger.info("Moonlight terminated gracefully.")
            except asyncio.TimeoutError:
                logger.info("Moonlight did not terminate in time - killing it!")
                ps_signal(self.__proc, kill=True)
                await self.process.wait()
        except ProcessLookupError:
            pass
        finally:
            self.process = None
            self.__proc = None

    async def wait(self):
        # Lazy import to improve CLI performance
        import asyncio

        if not self.process:
            return

        async def log_stream(stream: Optional[asyncio.StreamReader]):
            if not stream:
                logger.error("NULL Moonlight stream handle - output will not be saved!")
                return

            logger.info("Starting to save Moonlight output.")
            with open(constants.MOONLIGHT_LOG_FILE, "w", 1) as file:
                while not stream.at_eof():
                    data = await stream.readline()
                    file.write(data.decode())
            logger.info("Finished saving Moonlight output.")

        process_task = asyncio.create_task(self.process.wait())
        log_task = asyncio.create_task(log_stream(self.process.stdout))
        await asyncio.wait([process_task, log_task], return_when=asyncio.ALL_COMPLETED)

    @classmethod
    async def terminate_all_instances(cls):
        await cls.__kill_flatpak_app()
        await cls.__kill_any_moonlight_app()

    async def is_moonlight_installed(self):
        # Lazy import to improve CLI performance
        from . import utils
        import os

        if self.exec_path is None:
            flatpak_exec = self.__get_flatpak_exec()
            if flatpak_exec is None:
                logger.error("flatpak is not installed!")
                return False

            list_proc = await utils.create_subprocess_exec(flatpak_exec, "list", stderr_to_devnull=True)
            output, _ = await list_proc.communicate()
            if output:
                return output.decode().find(MoonlightProxy.flatpak_moonlight) != -1
        else:
            if os.path.isfile(self.exec_path):
                if os.access(self.exec_path, os.X_OK):
                    return True
                else:
                    logger.info(f"File \"{self.exec_path}\" is not an executable!")
            else:
                logger.info(f"\"{self.exec_path}\" is not a valid file!")

        return False
    
    @staticmethod
    def __get_flatpak_exec():
        import shutil
        return shutil.which("flatpak")
    
    def __get_exec_with_args(self):
        if self.exec_path is None:
            exec = self.__get_flatpak_exec()
            args = ["run", "--arch=x86_64", "--command=moonlight", self.flatpak_moonlight]

            if exec is None:
                raise Exception("Moonlight is not installed!")
        else:
            exec = self.exec_path
            args = []

        return exec, args
    
    @classmethod
    async def __kill_flatpak_app(cls):
        # Lazy import to improve CLI performance
        from . import utils

        flatpak_exec = cls.__get_flatpak_exec()
        if flatpak_exec is None:
            return

        kill_proc = await utils.create_subprocess_exec(flatpak_exec, "kill", MoonlightProxy.flatpak_moonlight)
        output, _ = await kill_proc.communicate()
        if output:
            newline = "\n"
            logger.info(f"flatpak kill output: {newline}{output.decode().strip(newline)}")

    @staticmethod
    async def __kill_any_moonlight_app():
        # Lazy import to improve CLI performance
        from .utils import pkill
        await pkill("moonlight")
