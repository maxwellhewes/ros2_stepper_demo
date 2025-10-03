#!/usr/bin/env python3
"""
Serial Bridge Node - ROS2 Subscriber
=====================================

EDUCATIONAL PURPOSE: This node teaches ROS2 SUBSCRIBING concepts
-----------------------------------------------------------------
Students will learn:
1. How to create a subscriber
2. How to handle incoming messages with callbacks
3. How to interface ROS2 with hardware (serial communication)
4. Error handling and connection management

FUNCTIONALITY:
--------------
Subscribes to the 'motor_angle' topic and forwards angle commands
to the Teensy microcontroller via USB serial connection.

ARCHITECTURE:
-------------
    [ ROS2 Topic Layer ]
             │
             │ publishes Float32
             │ on 'motor_angle'
             ▼
    ┌─────────────────────┐
    │   Serial Bridge     │
    │   (Subscriber)      │
    └──────────┬──────────┘
               │
               │ Serial Protocol:
               │ "A<angle>\n"
               ▼
    ┌──────────────────────┐
    │  Teensy 4.1 (USB)    │
    │  /dev/ttyACM0        │
    └──────────────────────┘

Author: [m.hewes, Boise State University, 2025]
"""

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32
import serial
import time
import sys
from typing import Optional


class SerialBridgeNode(Node):
    """
    ROS2 Node that subscribes to angle commands and forwards them via serial.
    
    This node demonstrates the SUBSCRIBER pattern in ROS2:
    - Creates a subscriber object
    - Defines a callback function to handle incoming messages
    - Processes messages and interfaces with external hardware
    """
    
    def __init__(self):
        """
        Initialize the Serial Bridge node.
        
        Educational Note:
            For subscriber nodes, initialization includes:
            1. Creating the node
            2. Declaring parameters
            3. Setting up the subscriber with a callback
            4. Initializing hardware connections
        """
        # Initialize the ROS2 node
        super().__init__('serial_bridge')
        
        # Declare ROS2 parameters
        # These can be set via command line or launch files
        self.declare_parameter('topic_name', 'motor_angle')
        self.declare_parameter('queue_size', 10)
        self.declare_parameter('serial_port', '/dev/ttyACM0')
        self.declare_parameter('baudrate', 115200)
        self.declare_parameter('timeout', 1.0)
        self.declare_parameter('max_velocity', 180.0)
        
        # Get parameter values
        topic_name = self.get_parameter('topic_name').value
        queue_size = self.get_parameter('queue_size').value
        self.serial_port = self.get_parameter('serial_port').value
        self.baudrate = self.get_parameter('baudrate').value
        self.timeout = self.get_parameter('timeout').value
        self.max_velocity = self.get_parameter('max_velocity').value
        
        # Serial connection (initialized later)
        self.serial_conn: Optional[serial.Serial] = None
        
        # Create a subscriber
        # WHAT IS A SUBSCRIBER?
        # - An object that receives messages from a topic
        # - When a message arrives, it calls a callback function
        # - Multiple subscribers can listen to the same topic
        #
        # Arguments:
        # - Float32: The message type we expect to receive
        # - topic_name: The topic to subscribe to
        # - callback: Function to call when messages arrive
        # - queue_size: How many messages to buffer
        self.subscription = self.create_subscription(
            Float32,
            topic_name,
            self.angle_callback,  # This function handles incoming messages
            queue_size
        )
        
        # Initialize serial connection
        self.connect_serial()
        
        self.get_logger().info('Serial Bridge initialized')
        self.get_logger().info(f'Subscribed to topic: {topic_name}')
    
    def connect_serial(self):
        """
        Establish connection to Teensy via USB serial.
        
        Educational Note:
            Serial communication is a common way to interface with
            microcontrollers. Key concepts:
            - Port: The device file (e.g., /dev/ttyACM0 on Linux)
            - Baudrate: Communication speed (both sides must match)
            - Timeout: How long to wait for responses
        """
        max_retries = 3
        retry_delay = 2.0
        
        for attempt in range(max_retries):
            try:
                self.get_logger().info(
                    f'Connecting to Teensy on {self.serial_port} '
                    f'at {self.baudrate} baud...'
                )
                
                # Open serial connection
                self.serial_conn = serial.Serial(
                    port=self.serial_port,
                    baudrate=self.baudrate,
                    timeout=self.timeout,
                    write_timeout=self.timeout
                )
                
                # Wait for Arduino to reset (it resets on serial connection)
                time.sleep(2.0)
                
                # Clear any startup messages
                if self.serial_conn.in_waiting:
                    self.serial_conn.read_all()
                
                self.get_logger().info('✓ Serial connection established')
                return True
                
            except serial.SerialException as e:
                self.get_logger().error(f'Serial communication error: {e}')
                self.get_logger().warning('Attempting to reconnect...')
                self.serial_conn = None
                self.connect_serial()
            except Exception as e:
                self.get_logger().error(f'Unexpected error: {e}')
    
    def cleanup(self):
        """
        Clean up resources before shutdown.
        
        Educational Note:
            Always close hardware connections properly!
            This prevents issues like locked serial ports.
        """
        if self.serial_conn and self.serial_conn.is_open:
            self.get_logger().info('Closing serial connection...')
            self.serial_conn.close()
            self.get_logger().info('✓ Serial connection closed')

    def angle_callback(self, msg: Float32):
        """
        Callback function that handles incoming angle commands.
        
        Args:
            msg: Float32 message containing the target angle
            
        Educational Note:
            CALLBACKS are the heart of ROS2 subscribers!
            - This function is automatically called when a message arrives
            - The message is passed as an argument
            - You can do any processing you want here
            - Keep callbacks fast - don't block for too long
        """
        angle = msg.data
        
        # Log the received message
        self.get_logger().info(f'Received angle command: {angle}°')
        
        # Validate angle range
        if (angle < 0 or angle > 360):
            self.get_logger().error(
                f'Invalid angle: {angle}. Must be 0-360 degrees. Ignoring.'
            )
            return
        
        # Send to Teensy if connected
        if self.serial_conn and self.serial_conn.is_open:
            self.send_angle_to_teensy(angle)
        else:
            self.get_logger().warning(
                'Serial connection not available. Attempting to reconnect...'
            )
            if not self.connect_serial():
                self.get_logger().error('Failed to reconnect. Command not sent.')

def send_angle_to_teensy(self, angle: float):
    """
    Send angle command to Teensy via serial.
    
    Args:
        angle: Target angle in degrees
        
    Educational Note:
        SERIAL PROTOCOL DESIGN
        We use a simple text-based protocol: "A<angle>\n"
        - 'A' prefix identifies this as an angle command
        - Angle is sent as ASCII text (human-readable)
        - '\n' newline marks the end of the command
        
        Why text instead of binary?
        - Easy to debug (can use serial monitor)
        - Human-readable
        - Simple to parse
        Good for education and prototyping!
    """
    try:
        # Format the command string
        # Example: "A90.5\n" for 90.5 degrees
        command = f"A{angle:.2f}\n"
        
        # Send command as bytes (serial uses bytes, not strings)
        self.serial_conn.write(command.encode('utf-8'))
        
        # Optional: Wait for acknowledgment from Teensy
        # This is good practice for robust communication
        time.sleep(0.01)  # Small delay to allow Teensy to process
        
        # Check if Teensy sent a response
        if self.serial_conn.in_waiting > 0:
            response = self.serial_conn.readline().decode('utf-8').strip()
            self.get_logger().debug(f'Teensy response: {response}')
        
        self.get_logger().info(f'✓ Sent to Teensy: {angle}°')
        
    except serial.SerialException as e:
        self.get_logger().error(f'Serial error while sending to Teensy: {e}')
    except Exception as e:
        self.get_logger().error(f'Unexpected error: {e}')


def main(args=None):
    """
    Main entry point for the serial_bridge node.
    
    Educational Note:
        This follows the same pattern as the motor_commander:
        1. Initialize ROS2
        2. Create node
        3. Spin (process callbacks)
        4. Clean up
    """
    
    # Initialize ROS2
    rclpy.init(args=args)
    
    # Create our node
    node = SerialBridgeNode()
    
    try:
        # Spin the node to process callbacks
        # WHAT IS SPINNING?
        # - ROS2 nodes need to "spin" to process incoming messages
        # - spin() blocks and handles callbacks as messages arrive
        # - Without spinning, subscribers won't receive messages!
        
        node.get_logger().info('Serial Bridge spinning... (Ctrl+C to exit)')
        rclpy.spin(node)
        
    except KeyboardInterrupt:
        node.get_logger().info('Shutdown requested')
    finally:
        # Clean up
        node.cleanup()
        node.destroy_node()
        rclpy.shutdown()


# Python script entry point
if __name__ == '__main__':
    attempt = 0
    MAX_RETRIES = 5
    RETRY_DELAY = 2 # seconds
    while attempt < MAX_RETRIES:
        try:
            main()
            break  # success, exit loop
        except serial.SerialException as e:
            print(f"[WARN] Connection attempt {attempt + 1}/{MAX_RETRIES} failed: {e}")
            
            attempt += 1
            if attempt < MAX_RETRIES:
                print(f"[INFO] Retrying in {RETRY_DELAY} seconds...")
                time.sleep(RETRY_DELAY)
            else:
                print(
                    "✗ Failed to connect to Teensy. Please check:\n"
                    "  1. Teensy is connected to the expected serial port\n"
                    "  2. You have permission to access the port\n"
                    "     (Try: sudo usermod -a -G dialout $USER)\n"
                    "  3. Firmware is uploaded to Teensy"
                )
                sys.exit(1)

