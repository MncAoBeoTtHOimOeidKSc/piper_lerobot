import time
from dataclasses import dataclass
from piper_sdk import *

#!/usr/bin/env python3
# -*-coding:utf8-*-
# 注意demo无法直接运行，需要pip安装sdk后才能运行
import time
from piper_sdk import *

@dataclass
class PIPERMotorsBusConfig:
    can_name: str
    motors: dict[str, tuple[int, str]]

class PIPERMotorsBus():
    def __init__(
        self,
        config: PIPERMotorsBusConfig
    ):
        self.piper = C_PiperInterface_V2(config.can_name)
        self.piper.ConnectPort()
        self.motors = config.motors
        self.reset_position = [0.0, 0.0, 0.0, 0.0, 0.4, 0.0, 0.0]
        self.factor = 57295.7795  # 1000*180/3.1415926
        self._is_enable = False

    @property
    def is_connected(self) -> bool:
        return self._is_enable

    def connect(self):
        while (not self.piper.EnablePiper()):
            time.sleep(0.01)
        self._is_enable = True
        # [fyh]关闭碰撞检测
        self.piper.CrashProtectionConfig(0, 0, 0, 0, 0, 0)

    def read(self):
        joint_msg = self.piper.GetArmJointMsgs()
        joint_state = joint_msg.joint_state

        gripper_msg = self.piper.GetArmGripperMsgs()
        gripper_state = gripper_msg.gripper_state

        return {
            "joint_1": joint_state.joint_1,
            "joint_2": joint_state.joint_2,
            "joint_3": joint_state.joint_3,
            "joint_4": joint_state.joint_4,
            "joint_5": joint_state.joint_5,
            "joint_6": joint_state.joint_6,
            "gripper": gripper_state.grippers_angle
        }

    def write(self, target_joint:list):
        joint_0 = round(target_joint[0]*self.factor)
        joint_1 = round(target_joint[1]*self.factor)
        joint_2 = round(target_joint[2]*self.factor)
        joint_3 = round(target_joint[3]*self.factor)
        joint_4 = round(target_joint[4]*self.factor)
        joint_5 = round(target_joint[5]*self.factor)
        gripper = round(target_joint[6]*1000*1000)

        self.piper.MotionCtrl_2(0x01, 0x01, 100, 0x00)
        self.piper.JointCtrl(joint_0, joint_1, joint_2, joint_3, joint_4, joint_5)
        self.piper.GripperCtrl(abs(gripper), 1000, 0x01, 0)

    def disconnect(self):
        """ 
            Move to reset position
        """
        self.write(target_joint=self.reset_position)