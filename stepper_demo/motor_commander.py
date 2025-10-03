#!/usr/bin/env python3
"""
Motor Commander Node - ROS2 Publisher
======================================

EDUCATIONAL PURPOSE: This node teaches ROS2 PUBLISHING concepts
------------------------------------------------------------
Students will learn:
1. How to create a ROS2 node
2. How to create a publisher
3. How to publish messages to a topic
4. Basic command-line interface design

FUNCTIONALITY:
--------------
Provides a simple CLI for sending angle commands to the motor.
Publishes Float32 messages to the 'motor_angle' topic.

ARCHITECTURE:
-------------
                    ┌──────────────────┐
                    │ Motor Commander  │
                    │   (Publisher)    │
                    └────────┬─────────┘
                             │
                             │ publishes Float32
                             │ on 'motor_angle'
                             ▼
                    [ ROS2 Topic Layer ]
                             │
                             │ subscribes
                             ▼
                    ┌─────────────────┐
                    │  Serial Bridge  │
                    │  (Subscriber)   │
                    └─────────────────┘

Author: [m.hewes, Boise State University, 2025]
"""

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32
import sys


class MotorCommanderNode(Node):
    """
    ROS2 Node that publishes angle commands to the motor.
    
    This node demonstrates the PUBLISHER pattern in ROS2:
    - Creates a publisher object
    - Publishes messages to a specific topic
    - Other nodes can subscribe to receive these messages
    """
    
    def __init__(self):
        """
        Initialize the Motor Commander node.
        
        Educational Note:
            The __init__ method is where we set up our ROS2 node:
            1. Call super().__init__() with the node name
            2. Create publishers
            3. Set up any parameters or timers
        """
        # Initialize the ROS2 node with a unique name
        # This name appears in 'ros2 node list' and logs
        super().__init__('motor_commander')
        
        # Declare ROS2 parameters with default values
        # Parameters can be overridden via command line or launch files
        self.declare_parameter('topic_name', 'motor_angle')
        self.declare_parameter('queue_size', 10)
        
        # Get parameter values
        topic_name = self.get_parameter('topic_name').value
        queue_size = self.get_parameter('queue_size').value
        
        # Create a publisher
        # WHAT IS A PUBLISHER?
        # - An object that sends messages to a topic
        # - Other nodes can subscribe to this topic to receive messages
        # - Multiple subscribers can listen to the same publisher
        #
        # Arguments:
        # - Float32: The message type we'll publish
        # - topic_name: The topic name (like a radio channel)
        # - queue_size: How many messages to buffer if network is slow
        self.publisher = self.create_publisher(
            Float32,
            topic_name,
            queue_size
        )
        
        self.get_logger().info(f'Motor Commander initialized')
        self.get_logger().info(f'Publishing to topic: {topic_name}')
    
    def publish_angle(self, angle: float):
        """
        Publish an angle command to the motor.
        
        Args:
            angle: Target angle in degrees (0-360)
            
        Educational Note:
            This method shows how to publish a message:
            1. Create a message object of the correct type
            2. Fill in the message data
            3. Call publisher.publish() to send it
        """
        # Validate angle is within safe range
        if angle < 0 or angle > 360:
            self.get_logger().error(
                f'Invalid angle: {angle}. Must be between 0 and 360 degrees.'
            )
            return False
        
        # Create a message object
        # std_msgs/Float32 has a single field called 'data'
        msg = Float32()
        msg.data = float(angle)
        
        # Publish the message
        # This sends the message to all subscribers on this topic
        self.publisher.publish(msg)
        
        # Log the action for feedback
        self.get_logger().info(f'Published angle: {angle}°')
        return True
    
    def run_interactive_mode(self):
        """
        Run an interactive command-line interface.
        
        Educational Note:
            This demonstrates a simple user interface for ROS2.
            In real applications, you might use:
            - RQt GUI tools
            - Web interfaces
            - Mobile apps
            But CLI is great for learning and debugging!
        """
        print("\n" + "="*60)
        print(" MOTOR COMMANDER - Interactive Mode")
        print("="*60)
        print("\nCommands:")
        print("  • Enter an angle (0-360) to move the motor")
        print("  • Type 'quit' or 'q' to exit")
        print("  • Ctrl+C also exits")
        print("="*60 + "\n")
        
        while rclpy.ok():  # Continue while ROS2 is running
            try:
                # Get user input
                user_input = input("Enter angle (0-360°): ").strip()
                
                # Check for exit commands
                if user_input.lower() in ['quit', 'q', 'exit']:
                    print("Exiting Motor Commander...")
                    break
                
                # Try to parse as float
                try:
                    angle = float(user_input)
                    self.publish_angle(angle)
                except ValueError:
                    print("⚠ Invalid input. Please enter a number between 0 and 360")
                
            except KeyboardInterrupt:
                print("\n\nExiting Motor Commander...")
                break
            except EOFError:
                break


def main(args=None):
    """
    Main entry point for the motor_commander node.
    
    Educational Note:
        This is the standard structure for a ROS2 Python node:
        1. Initialize ROS2
        2. Create your node
        3. Run your node logic
        4. Clean up when done
    """
    
    # Initialize the ROS2 Python client library
    # This MUST be called before creating any ROS2 objects
    rclpy.init(args=args)
    
    # Create our node
    node = MotorCommanderNode()
    
    # Check if we're in interactive mode or single-command mode
    if len(sys.argv) > 1:
        # Single command mode: publish one angle and exit
        try:
            angle = float(sys.argv[1])
            node.publish_angle(angle)
        except ValueError:
            node.get_logger().error(
                f"Invalid angle: {sys.argv[1]}. Usage: motor_commander [angle]"
            )
    else:
        # Interactive mode: continuous CLI
        try:
            node.run_interactive_mode()
        except KeyboardInterrupt:
            pass
    
    # Clean up
    node.destroy_node()
    rclpy.shutdown()


# Python script entry point
if __name__ == '__main__':
    main()