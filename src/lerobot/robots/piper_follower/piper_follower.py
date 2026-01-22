import logging
import time
from functools import cached_property
from typing import Any

from lerobot.cameras.utils import make_cameras_from_configs
from lerobot.motors.piper import PIPERMotorsBus, PIPERMotorsBusConfig

from ..robot import Robot
from .config_piper_follower import PIPERFollowerConfig

logger = logging.getLogger(__name__)


class PIPERFollower(Robot):
    """
    PIPER follower using piper sdk
    """

    config_class = PIPERFollowerConfig
    name = "piper_follower"

    def __init__(self, config: PIPERFollowerConfig):
        super().__init__(config)
        self.config = config
        bus_config = PIPERMotorsBusConfig(
            can_name="can_follower",
            motors={
                "joint_1": (1, "agilex_piper"),
                "joint_2": (2, "agilex_piper"),
                "joint_3": (3, "agilex_piper"),
                "joint_4": (4, "agilex_piper"),
                "joint_5": (5, "agilex_piper"),
                "joint_6": (6, "agilex_piper"),
                "gripper": (7, "agilex_piper"),
            }
        )
        self.bus = PIPERMotorsBus(config=bus_config)
        self.cameras = make_cameras_from_configs(config.cameras)

    @property
    def _motors_ft(self) -> dict[str, type]:
        return {f"{motor}.pos": float for motor in self.bus.motors}

    @property
    def _cameras_ft(self) -> dict[str, tuple]:
        return {
            cam: (self.config.cameras[cam].height, self.config.cameras[cam].width, 3) for cam in self.cameras
        }

    @cached_property
    def observation_features(self) -> dict[str, type | tuple]:
        return {**self._motors_ft, **self._cameras_ft}

    @cached_property
    def action_features(self) -> dict[str, type]:
        return self._motors_ft

    @property
    def is_connected(self) -> bool:
        return self.bus.is_connected and all(cam.is_connected for cam in self.cameras.values())

    def connect(self) -> None:
        self.bus.connect()

        for cam in self.cameras.values():
            cam.connect()

    def get_observation(self) -> dict[str, Any]:
        # Read arm position
        obs_dict = self.bus.read()
        obs_dict = {f"{motor}.pos": val for motor, val in obs_dict.items()}

        # Capture images from cameras
        for cam_key, cam in self.cameras.items():
            obs_dict[cam_key] = cam.async_read()

        return obs_dict

    def send_action(self, action: dict[str, Any]) -> dict[str, Any]:
        #[fyh]数据长这样target_joints = [1.2, 1.0, 0.8 ...] read和motors定义joint命名要对应，write没关系
        target_joints = [action[f"{motor}.pos"] for motor in self.bus.motors]

        self.bus.write(target_joints)
        return action

    def disconnect(self):
        self.bus.disconnect()
        for cam in self.cameras.values():
            cam.disconnect()

    """
    没有实际作用但是lerobot程序初始化需要
    """
    @property
    def is_calibrated(self) -> bool:
        return

    def calibrate(self) -> None:
        return

    def configure(self) -> None:
        return

    def setup_motors(self) -> None:
        return