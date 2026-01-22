import logging
import time

from lerobot.motors.piper import PIPERMotorsBus, PIPERMotorsBusConfig

from ..teleoperator import Teleoperator
from .config_piper_leader import PIPERLeaderConfig

logger = logging.getLogger(__name__)


class PIPERLeader(Teleoperator):
    """
    PIPER leader using piper sdk
    """

    config_class = PIPERLeaderConfig
    name = "piper_leader"

    def __init__(self, config: PIPERLeaderConfig):
        super().__init__(config)
        self.config = config
        bus_config = PIPERMotorsBusConfig(
            can_name="can_master",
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

    @property
    def action_features(self) -> dict[str, type]:
        return {f"{motor}.pos": float for motor in self.bus.motors}

    @property
    def feedback_features(self) -> dict[str, type]:
        return {}

    @property
    def is_connected(self) -> bool:
        return self.bus.is_connected

    def connect(self, calibrate: bool = True) -> None:
        return

    def get_action(self) -> dict[str, float]:
        action_raw = self.bus.read()
        joint_factor = 57295.7795
        # [fyh]人可以理解的数据一套，机器理解的数据一套，这里除，写的时候再乘
        action = {
            f"{motor}.pos": val / joint_factor if motor != "gripper" else val / 1_000_000
            for motor, val in action_raw.items()
        }

        return action

    #预留反馈接口
    def send_feedback(self, feedback: dict[str, float]) -> None:
        return

    def disconnect(self) -> None:
        self.bus.disconnect()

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