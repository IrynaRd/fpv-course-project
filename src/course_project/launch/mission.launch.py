from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, Shutdown
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    share = get_package_share_directory("course_project")
    experiment = LaunchConfiguration("experiment")
    route = LaunchConfiguration("route")

    params = [
        share + "/config/mission_params.yaml",
        [share, "/config/routes/", route, ".yaml"],
        [share, "/config/experiments/", experiment, ".yaml"],
    ]

    def node(executable, name, **kwargs):
        return Node(
            package="course_project",
            executable=executable,
            name=name,
            parameters=params,
            output="screen",
            **kwargs,
        )

    return LaunchDescription(
        [
            DeclareLaunchArgument(
                "experiment",
                default_value="smoothing_changes_cease",
            ),
            DeclareLaunchArgument(
                "route",
                default_value="r02",
            ),
            Node(
                package="slam_toolbox",
                executable="async_slam_toolbox_node",
                name="slam_toolbox",
                output="screen",
                parameters=[share + "/config/slam_params.yaml"],
            ),
            node("planner_node", "planner"),
            node("path_follower_node", "path_follower"),
            node("safety_monitor_node", "safety_monitor"),
            node("logger_node", "mission_logger"),
            node(
                "mission_manager_node",
                "mission_manager",
                on_exit=Shutdown(reason="mission finished"),
            ),
        ]
    )