import os
import xacro
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument, RegisterEventHandler
from launch.substitutions import LaunchConfiguration
from launch.event_handlers import OnProcessExit
from ament_index_python.packages import get_package_share_directory
from moveit_configs_utils import MoveItConfigsBuilder


def generate_launch_description():

    is_sim = LaunchConfiguration("is_sim")
    
    is_sim_arg = DeclareLaunchArgument(
        "is_sim",
        default_value="True"
    )

    # Dossier du package
    package_dir = get_package_share_directory("robot_description_moveit")

    # Chemins vers les fichiers xacro et yaml
    xacro_file = os.path.join(package_dir, "config", "robot_description.urdf.xacro")
    controllers_file = os.path.join(package_dir, "config", "ros2_controllers.yaml")

    # Traitement du fichier URDF/Xacro pour récupérer le robot_description
    robot_description_raw = xacro.process_file(xacro_file).toxml()
    robot_description = {"robot_description": robot_description_raw}

    # Configuration MoveIt
    moveit_config = (
        MoveItConfigsBuilder("robot_description", package_name="robot_description_moveit")
        .robot_description(file_path=xacro_file)
        .robot_description_semantic(file_path="config/robot_description.srdf")
        .trajectory_execution(file_path="config/moveit_controllers.yaml")
        .to_moveit_configs()
    )

    # 1. Robot State Publisher
    robot_state_publisher_node = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        output="screen",
        parameters=[robot_description, {"use_sim_time": is_sim}],
    )

    # 2. Ros2 Control Node (CORRIGÉ ICI : on remet robot_description)
    ros2_control_node = Node(
        package="controller_manager",
        executable="ros2_control_node",
        parameters=[robot_description, controllers_file], # <--- C'est la ligne importante
        output="screen",
    )

    # 3. Spawner pour le Joint State Broadcaster
    joint_state_broadcaster_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["joint_state_broadcaster", "--controller-manager", "/controller_manager"],
    )

    # 4. Spawner pour votre Arm Controller
    arm_controller_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["arm_controller", "--controller-manager", "/controller_manager"],
    )

    # 5. Move Group Node
    move_group_node = Node(
        package="moveit_ros_move_group",
        executable="move_group",
        output="screen",
        parameters=[
            moveit_config.to_dict(), 
            {"use_sim_time": is_sim},
            {"publish_robot_description_semantic": True}
        ],
        arguments=["--ros-args", "--log-level", "info"],
    )

    # 6. RViz
    rviz_config = os.path.join(package_dir, "config", "moveit.rviz")
    rviz_node = Node(
        package="rviz2",
        executable="rviz2",
        name="rviz2",
        output="log",
        arguments=["-d", rviz_config],
        parameters=[
            moveit_config.robot_description,
            moveit_config.robot_description_semantic,
            moveit_config.robot_description_kinematics,
            moveit_config.joint_limits,
        ],
    )

    # On attend que le joint_state_broadcaster soit lancé avant de lancer le arm_controller
    delay_arm_controller_spawner = RegisterEventHandler(
        event_handler=OnProcessExit(
            target_action=joint_state_broadcaster_spawner,
            on_exit=[arm_controller_spawner],
        )
    )

    return LaunchDescription(
        [
            is_sim_arg,
            robot_state_publisher_node,
            ros2_control_node,
            joint_state_broadcaster_spawner,
            delay_arm_controller_spawner,
            move_group_node, 
            rviz_node
        ]
    )