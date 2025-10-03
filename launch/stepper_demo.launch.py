"""
Stepper Demo Launch File
=========================

EDUCATIONAL PURPOSE: Introduction to ROS2 Launch Files
-------------------------------------------------------
Students will learn:
1. What launch files are and why they're useful
2. How to start multiple nodes simultaneously
3. How to pass parameters to nodes
4. How to load configuration from YAML files

WHAT IS A LAUNCH FILE?
----------------------
A launch file is a Python script that automates starting multiple ROS2 nodes
with specific configurations. Instead of manually running each node in separate
terminals, you can start your entire system with one command:

    ros2 launch stepper_demo stepper_demo.launch.py

BENEFITS:
---------
- Start multiple nodes with one command
- Consistent configuration across nodes
- Easy to modify parameters without changing code
- Reproducible system setup
- Great for demonstrations and testing

Author: [Your Name]
"""

from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument, LogInfo
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare
import os


def generate_launch_description():
    """
    Generate the launch description for the stepper motor demo.
    
    Educational Note:
        Every ROS2 launch file must have this function.
        It returns a LaunchDescription object containing all the
        nodes and actions to execute.
    """
    
    # ========================================================================
    # STEP 1: Locate the configuration file
    # ========================================================================
    # FindPackageShare finds the installation directory of our package
    # PathJoinSubstitution combines paths in a cross-platform way
    
    config_file = PathJoinSubstitution([
        FindPackageShare('stepper_demo'),
        'config',
        'motor_params.yaml'
    ])
    
    # ========================================================================
    # STEP 2: Declare launch arguments
    # ========================================================================
    # Launch arguments allow users to override settings from the command line
    # Example: ros2 launch stepper_demo stepper_demo.launch.py serial_port:=/dev/ttyUSB0
    
    serial_port_arg = DeclareLaunchArgument(
        'serial_port',
        default_value='/dev/ttyACM0',
        description='USB serial port for Teensy (e.g., /dev/ttyACM0, COM3)'
    )
    
    baudrate_arg = DeclareLaunchArgument(
        'baudrate',
        default_value='115200',
        description='Serial communication baud rate'
    )
    
    topic_name_arg = DeclareLaunchArgument(
        'topic_name',
        default_value='motor_angle',
        description='ROS2 topic name for angle commands'
    )
    
    use_sim_time_arg = DeclareLaunchArgument(
        'use_sim_time',
        default_value='false',
        description='Use simulation time (for playing back recorded data)'
    )
    
    # ========================================================================
    # STEP 3: Define the Serial Bridge Node
    # ========================================================================
    # This node subscribes to angle commands and forwards them to Teensy
    
    serial_bridge_node = Node(
        package='stepper_demo',           # Package name
        executable='serial_bridge',       # Executable name (from setup.py)
        name='serial_bridge',             # Node name (appears in ros2 node list)
        output='screen',                  # Print output to terminal
        parameters=[
            config_file,                  # Load parameters from YAML
            {
                # Override specific parameters from launch arguments
                'serial_port': LaunchConfiguration('serial_port'),
                'baudrate': LaunchConfiguration('baudrate'),
                'topic_name': LaunchConfiguration('topic_name'),
                'use_sim_time': LaunchConfiguration('use_sim_time'),
            }
        ],
        # Respawn if node crashes (useful for hardware nodes)
        respawn=True,
        respawn_delay=2.0,
    )
    
    # ========================================================================
    # STEP 4: Define informational message
    # ========================================================================
    # Display helpful information when launching
    
    info_message = LogInfo(
        msg=[
            '\n',
            '='*70, '\n',
            'Stepper Motor Demo - ROS2 System Started', '\n',
            '='*70, '\n',
            'Nodes Running:', '\n',
            '  • serial_bridge - Forwards ROS2 messages to Teensy', '\n',
            '\n',
            'To send commands:', '\n',
            '  1. Interactive mode:', '\n',
            '     ros2 run stepper_demo motor_commander', '\n',
            '  2. Single command:', '\n',
            '     ros2 run stepper_demo motor_commander 90', '\n',
            '  3. Using ROS2 topic:', '\n',
            '     ros2 topic pub /motor_angle std_msgs/Float32 "data: 90.0"', '\n',
            '\n',
            'Useful commands:', '\n',
            '  • View active nodes:    ros2 node list', '\n',
            '  • View topics:          ros2 topic list', '\n',
            '  • Monitor messages:     ros2 topic echo /motor_angle', '\n',
            '  • View parameters:      ros2 param list', '\n',
            '  • Kill all nodes:       Ctrl+C', '\n',
            '='*70, '\n'
        ]
    )
    
    # ========================================================================
    # STEP 5: Return the LaunchDescription
    # ========================================================================
    # Combine all launch arguments, nodes, and actions into one description
    
    return LaunchDescription([
        # Launch arguments
        serial_port_arg,
        baudrate_arg,
        topic_name_arg,
        use_sim_time_arg,
        
        # Informational message
        info_message,
        
        # Nodes
        serial_bridge_node,
        
        # Educational Note:
        # We don't auto-start motor_commander in the launch file because:
        # 1. It's an interactive tool (requires user input)
        # 2. Users should manually start it when ready to send commands
        # 3. This teaches the distinction between background services
        #    (serial_bridge) and interactive tools (motor_commander)
    ])


# ============================================================================
# ADDITIONAL EDUCATIONAL NOTES
# ============================================================================

"""
LAUNCH FILE BEST PRACTICES:
---------------------------
1. Always include descriptive comments
2. Use launch arguments for flexibility
3. Load configuration from YAML files
4. Set output='screen' for visibility during development
5. Consider respawn for critical nodes
6. Group related parameters together

COMMON LAUNCH FILE PATTERNS:
----------------------------
- Starting multiple nodes: Add more Node() objects to the list
- Conditional launching: Use IfCondition, UnlessCondition
- Delayed start: Use TimerAction
- Running external programs: Use ExecuteProcess
- Including other launch files: Use IncludeLaunchDescription

DEBUGGING LAUNCH FILES:
-----------------------
If your launch file doesn't work:
1. Check syntax errors (Python syntax)
2. Verify package and executable names
3. Check file paths (config files, etc.)
4. Look for error messages in terminal
5. Test nodes individually first (ros2 run ...)
6. Use --show-args to see available launch arguments

COMMAND LINE EXAMPLES:
----------------------
# Start with default parameters
ros2 launch stepper_demo stepper_demo.launch.py

# Override serial port
ros2 launch stepper_demo stepper_demo.launch.py serial_port:=/dev/ttyUSB0

# Override multiple parameters
ros2 launch stepper_demo stepper_demo.launch.py serial_port:=/dev/ttyACM1 baudrate:=9600

# Show available launch arguments
ros2 launch stepper_demo stepper_demo.launch.py --show-args
"""