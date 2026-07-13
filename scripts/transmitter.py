import socket
import time
import argparse
import sys

def run_transmitter(target_ip: str, port: int, rate: float):
    """
    Continuous packet transmitter (Layer 1)
    Sends small UDP packets at a configured frequency to the receiver to allow CSI sampling.
    """
    print(f"Starting WiFi transmitter...")
    print(f"Target Receiver IP: {target_ip}")
    print(f"Target UDP Port: {port}")
    print(f"Transmission rate: {rate} Hz (interval: {1.0/rate:.3f} seconds)")
    
    # Establish UDP socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    
    packet_count = 0
    interval = 1.0 / rate
    payload = b"CSI_BEACON_PKT_"
    
    try:
        while True:
            packet_count += 1
            # Pack sequence number into payload
            data = payload + str(packet_count).encode()
            
            # Send packet
            sock.sendto(data, (target_ip, port))
            
            if packet_count % 100 == 0:
                print(f"Transmitted {packet_count} packets successfully...")
                
            time.sleep(interval)
    except KeyboardInterrupt:
        print("\nTransmitter terminated by user.")
    except Exception as e:
        print(f"\nTransmission error: {str(e)}")
    finally:
        sock.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="WiFi CSI Transmitter Beacon generator (UDP).")
    parser.add_argument("--ip", type=str, default="192.168.4.1", help="Receiver ESP32-S3 IP Address (default: 192.168.4.1 when receiver hosts AP)")
    parser.add_argument("--port", type=int, default=8082, help="UDP destination port (default: 8082)")
    parser.add_argument("--rate", type=float, default=10.0, help="Transmission rate in Hz (default: 10.0 Hz)")
    
    args = parser.parse_args()
    
    try:
        run_transmitter(args.ip, args.port, args.rate)
    except Exception as e:
        print(f"Error starting transmitter: {str(e)}")
        sys.exit(1)
