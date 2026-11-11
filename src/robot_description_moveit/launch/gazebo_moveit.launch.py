import os
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    GroupAction,
    IncludeLaunchDescription,
    OpaqueFunction,
    SetEnvironmentVariable,
    TimerAction,
)
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import (
    EnvironmentVariable,
    LaunchConfiguration,
)
from launch_ros.actions import Node, SetParameter     # ← AJOUT
from moveit_configs_utils import MoveItConfigsBuilder
from moveit_configs_utils.launches import (
    generate_move_group_launch,
    generate_moveit_rviz_launch,
)
import xacro


def generate_launch_description():
    robot_package = "robot_description"
    moveit_package = "robot_description_moveit"
    robot_share = get_package_share_directory(robot_package)
    moveit_share = get_package_share_directory(moveit_package)

    moveit_config = MoveItConfigsBuilder(
        "robot_description",
        package_name=moveit_package,
    ).to_moveit_configs()

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            str(
                Path(get_package_share_directory("ros_gz_sim"))
                / "launch"
                / "gz_sim.launch.py"
            )
        ),
        launch_arguments={"gz_args": "-r empty.sdf"}.items(),
    )

    def configure_and_start(context):
        unitree_gripper = LaunchConfiguration("unitree_gripper").perform(context)
        xacro_file = Path(moveit_share) / "config" / "robot_description.urdf.xacro"
        robot_description = xacro.process_file(
            str(xacro_file),
            mappings={
                "UnitreeGripper": unitree_gripper,
                "initial_positions_file": str(
                    Path(moveit_share) / "config" / "initial_positions.yaml"
                ),
            },
        ).toxml()

        robot_description = robot_description.replace(
            str(Path(moveit_share) / "config" / "moveit_controllers.yaml"),
            str(Path(moveit_share) / "config" / "ros2_controllers.yaml"),
        )
        robot_description = robot_description.replace(
            "<plugin>mock_components/GenericSystem</plugin>",
            "<plugin>gz_ros2_control/GazeboSimSystem</plugin>",
        )

        moveit_config.robot_description = {
            "robot_description": robot_description,
        }

        return [
            Node(
                package="robot_state_publisher",
                executable="robot_state_publisher",
                name="robot_state_publisher",
                output="screen",
                parameters=[
                    {"robot_description": robot_description},
                    {"use_sim_time": True},                    # ← AJOUT
                ],
            ),
            Node(
                package="ros_gz_sim",
                executable="create",
                name="spawn_robot",
                output="screen",
                arguments=[
                    "-topic", "robot_description",
                    "-name", "robot_description",
                    "-z", "0.0",
                ],
            ),
            TimerAction(
                period=4.0,
                actions=[
                    Node(
                        package="controller_manager",
                        executable="spawner",
                        arguments=[
                            "joint_state_broadcaster",
                            "--controller-manager", "/controller_manager",
                        ],
                        output="screen",
                        parameters=[{"use_sim_time": True}],   # ← AJOUT
                    ),
                    Node(
                        package="controller_manager",
                        executable="spawner",
                        arguments=[
                            "arm_controller",
                            "--controller-manager", "/controller_manager",
                        ],
                        output="screen",
                        parameters=[{"use_sim_time": True}],   # ← AJOUT
                    ),
                ],
            ),
            # MoveIt move_group — hérite de SetParameter global
            generate_move_group_launch(moveit_config),
            GroupAction(
                actions=[generate_moveit_rviz_launch(moveit_config)],
                condition=IfCondition(LaunchConfiguration("use_rviz")),
            ),
        ]

    return LaunchDescription(
        [
            DeclareLaunchArgument(
                "unitree_gripper",
                default_value="false",
                description="Load the optional Unitree gripper",
            ),
            DeclareLaunchArgument(
                "use_rviz",
                default_value="true",
                description="Start RViz with the MoveIt configuration",
            ),
            SetEnvironmentVariable(
                "GZ_SIM_RESOURCE_PATH",
                [
                    os.path.dirname(robot_share),
                    os.pathsep,
                    EnvironmentVariable("GZ_SIM_RESOURCE_PATH", default_value=""),
                ],
            ),
            # ⭐ LA LIGNE QUI CHANGE TOUT : propage use_sim_time=true à TOUS les nœuds
            SetParameter(name="use_sim_time", value=True),
            gazebo,
            OpaqueFunction(function=configure_and_start),
        ]
    )