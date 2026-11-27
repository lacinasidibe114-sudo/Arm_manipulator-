<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&height=210&color=0:070A10,55:0B2A33,100:0FB5A0&text=Arm%20Manipulator&fontColor=E8F3F1&fontSize=46&fontAlignY=36&desc=Bras%206%20axes%20et%20buste%20humano%C3%AFde%20%C2%B7%20MoveIt%202&descAlignY=57&descSize=17&animation=fadeIn" alt="Arm Manipulator : Bras 6 axes et buste humanoïde · MoveIt 2" width="100%" />

<p>
  <img src="https://img.shields.io/badge/ROS%202-Humble-22314E?style=flat-square&logo=ros&logoColor=white" alt="ROS 2 Humble" />
  <img src="https://img.shields.io/badge/MoveIt%202-planification-1E40AF?style=flat-square" alt="MoveIt 2 planification" />
  <img src="https://img.shields.io/badge/ros2__control-hardware-0F766E?style=flat-square" alt="ros2_control hardware" />
  <img src="https://img.shields.io/badge/Gazebo-Fortress-F58113?style=flat-square" alt="Gazebo Fortress" />
</p>

<p><b><a href="https://lacinasidibe114-sudo.github.io/lacina-portfolio/">Portfolio</a> · <a href="https://github.com/lacinasidibe114-sudo">Tous mes projets</a></b></p>

</div>

## En bref

Ce workspace regroupe mes travaux de **manipulation robotique avec MoveIt 2** sur deux modèles :

1. **Un bras série 6 axes avec pince**, modélisé en URDF/Xacro, simulé dans Gazebo et piloté par `ros2_control`.
2. **Un buste humanoïde (R1-A5)** à 13 articulations : taille, deux bras de 5 axes et une tête pan/tilt, avec deux groupes de planification indépendants.

L'objectif est de maîtriser toute la chaîne : modélisation cinématique → configuration MoveIt 2 → planification sans collision → exécution par un contrôleur de trajectoire, en simulation puis sur servomoteurs (via [`pca_servo_hardware`](https://github.com/lacinasidibe114-sudo/pca_servo_hardware)).

## Modèles

| Modèle | Articulations | Groupes MoveIt | Packages |
|---|---|---|---|
| Bras 6 axes | `joint1` … `joint6` + `jointGripper` | bras | `robot_description`, `robot_description_moveit` |
| Buste R1-A5 | `waist_yaw`, bras gauche/droit (épaule ×3, coude, poignet), tête (pitch, yaw) | `left_arm`, `right_arm` + poses nommées | `robot_description_complet`, `robot_description_complet_moveit` |

## Chaîne de commande

```mermaid
flowchart LR
    RVIZ["RViz<br/>MotionPlanning"] --> MG["move_group<br/>MoveIt 2"]
    MG -->|"cinématique inverse<br/>kinematics.yaml"| MG
    MG -->|"trajectoire planifiée"| JTC["arm_controller<br/>JointTrajectoryController · 100 Hz"]
    JTC --> HW{"ros2_control"}
    HW -->|simulation| GZ["Gazebo<br/>gz_ros2_control"]
    HW -->|réel| SERVO["PCA9685 + servos<br/>pca_servo_hardware"]
    HW --> JSB["joint_state_broadcaster"] --> MG
```

## Packages

| Package | Contenu |
|---|---|
| `robot_description` | Bras 6 axes : `robot.urdf.xacro`, constantes, Gazebo, `ros2_control`, `gazebo.launch.py` |
| `robot_description_moveit` | Configuration MoveIt 2 du bras (SRDF, limites, cinématique, contrôleurs), `demo.launch.py`, `gazebo_moveit.launch.py` |
| `robot_description_complet` | Buste humanoïde R1-A5 (`r1_a5.urdf.xacro`) |
| `robot_description_complet_moveit` | Configuration MoveIt 2 du buste (groupes `left_arm` / `right_arm`, poses initiales, Pilz) |
| `controller` | `arm_controller.yaml` (JointTrajectoryController position) et `controller.launch.py` |

## Démarrage rapide

```bash
git clone https://github.com/lacinasidibe114-sudo/Arm_manipulator-.git ~/arm_ws
cd ~/arm_ws
rosdep install --from-paths src -y --ignore-src
colcon build && source install/setup.bash

# Bras 6 axes : démo MoveIt 2 dans RViz
ros2 launch robot_description_moveit demo.launch.py

# Bras 6 axes : MoveIt 2 + simulation Gazebo
ros2 launch robot_description_moveit gazebo_moveit.launch.py

# Buste humanoïde : démo MoveIt 2 (deux bras)
ros2 launch robot_description_complet_moveit demo.launch.py
```

## Prochaines étapes

- Tâches de saisie et dépose scriptées avec l'API MoveIt (`MoveGroupInterface`).
- Exécution sur le prototype réel à servomoteurs et mesure de l'erreur de position.

---

<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&section=footer&height=110&color=0:0FB5A0,45:0B2A33,100:070A10" width="100%" alt="" />

<sub><b>Lacina Sidibé</b> · Élève-ingénieur Robotique &amp; IA · <a href="https://lacinasidibe114-sudo.github.io/lacina-portfolio/">Portfolio</a> · en recherche de PFE 2027</sub>

</div>
