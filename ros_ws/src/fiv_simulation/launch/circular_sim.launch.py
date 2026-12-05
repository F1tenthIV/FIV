import os

import yaml
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.substitutions import Command
from launch_ros.actions import Node


def generate_launch_description():
    simulation_share = get_package_share_directory('fiv_simulation')
    simulator_share = get_package_share_directory('f1tenth_gym_ros')
    with open(
        os.path.join(simulation_share, 'config', 'circular_sim.yaml'),
        'r',
        encoding='utf-8',
    ) as config_file:
        config = yaml.safe_load(config_file)['bridge']['ros__parameters']

    map_path = os.path.join(simulation_share, 'maps', 'circular_track')
    config['map_path'] = map_path
    map_yaml = map_path + '.yaml'
    has_opponent = config['num_agent'] > 1

    actions = [
        Node(
            package='f1tenth_gym_ros',
            executable='gym_bridge',
            name='bridge',
            parameters=[config],
            output='screen',
        ),
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz',
            arguments=[
                '-d',
                os.path.join(simulator_share, 'launch', 'gym_bridge.rviz'),
            ],
            output='screen',
        ),
        Node(
            package='nav2_map_server',
            executable='map_server',
            parameters=[{
                'yaml_filename': map_yaml,
                'topic': 'map',
                'frame_id': 'map',
                'use_sim_time': True,
            }],
            output='screen',
        ),
        Node(
            package='nav2_lifecycle_manager',
            executable='lifecycle_manager',
            name='lifecycle_manager_localization',
            parameters=[{
                'use_sim_time': True,
                'autostart': True,
                'node_names': ['map_server'],
            }],
            output='screen',
        ),
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='ego_robot_state_publisher',
            parameters=[{
                'robot_description': Command([
                    'xacro ',
                    os.path.join(
                        simulator_share,
                        'launch',
                        'ego_racecar.xacro',
                    ),
                ]),
            }],
            remappings=[('/robot_description', 'ego_robot_description')],
            output='screen',
        ),
    ]

    if has_opponent:
        actions.append(
            Node(
                package='robot_state_publisher',
                executable='robot_state_publisher',
                name='opp_robot_state_publisher',
                parameters=[{
                    'robot_description': Command([
                        'xacro ',
                        os.path.join(
                            simulator_share,
                            'launch',
                            'opp_racecar.xacro',
                        ),
                    ]),
                }],
                remappings=[('/robot_description', 'opp_robot_description')],
                output='screen',
            )
        )

    return LaunchDescription(actions)
