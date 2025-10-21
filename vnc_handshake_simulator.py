import socket
import sys


def vnc_handshake(host, port):
    """
    Simulates the initial stages of the VNC protocol handshake.
    """
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(5)  # Set a 5-second timeout
            print(f"Connecting to {host}:{port}...")
            s.connect((host, port))
            print("Connected.")

            # 1. ProtocolVersion handshake
            try:
                print("Waiting for server protocol version...")
                server_version = s.recv(12)
                if not server_version:
                    print("Did not receive server version. Exiting.")
                    return
            except socket.timeout:
                print("Timeout waiting for server protocol version. Exiting.")
                return

            server_version_str = server_version.decode("utf-8").strip()
            print(f"Server protocol version: {server_version_str}")

            # Respond with the same version
            s.sendall(server_version)
            print(f"Client protocol version sent: {server_version_str}")

            # 2. Security handshake
            # Server sends the number of security types, or a single type if VeNCrypt is used
            security_types_msg = s.recv(1)
            num_security_types = security_types_msg[0]

            if num_security_types == 0:
                # Connection failed
                reason_length = int.from_bytes(s.recv(4), "big")
                reason = s.recv(reason_length).decode("utf-8")
                print(f"Server sent 0 security types. Reason: {reason}")
                return

            security_types = s.recv(num_security_types)
            print(f"Server supported security types: {list(security_types)}")

            # Client selects a security type.
            # Type 1: None
            # Type 2: VNC Authentication
            # Type 19: VeNCrypt
            selected_type = b"\x00"

            if 19 in security_types:  # VeNCrypt
                selected_type = b"\x13"
            elif 1 in security_types:  # None
                selected_type = b"\x01"
            elif 2 in security_types:  # VNC Auth
                selected_type = b"\x02"
            else:
                # If neither is supported, just pick the first one the server sent.
                selected_type = bytes([security_types[0]])

            s.sendall(selected_type)
            print(f"Client selected security type: {selected_type[0]}")

            if selected_type == b"\x13":
                print("Handling VeNCrypt handshake.")
                # VeNCrypt version handshake
                server_vencrypt_version = s.recv(2)
                print(f"Server VeNCrypt version: {server_vencrypt_version.hex()}")
                s.sendall(server_vencrypt_version)  # Respond with same version
                print(f"Client VeNCrypt version sent: {server_vencrypt_version.hex()}")
                # After this, the server would send a list of subtypes.
                # For this simulation, we will stop here.
                print("Simulation of VeNCrypt handshake is complete.")
                return

            # 3. SecurityResult
            if selected_type == b"\x02":  # VNC Authentication
                # For VNC Auth, the server sends a 16-byte challenge immediately.
                challenge = s.recv(16)
                print(f"Received VNC authentication challenge: {challenge.hex()}")
                print(
                    "Client would now encrypt this challenge with the password and send it back."
                )
                print("The server will then respond with a SecurityResult message.")
                print("Simulation of handshake stages is complete.")
                # After sending the encrypted response, we would expect a SecurityResult.
                # For this simulation, we will stop here.
                return

            # For other types, like 'None', we expect a SecurityResult message.
            security_result = s.recv(4)
            result_code = int.from_bytes(security_result, "big")

            if result_code == 0:
                print("Security handshake successful.")
            else:
                reason_length = int.from_bytes(s.recv(4), "big")
                reason = s.recv(reason_length).decode("utf-8", errors="ignore")
                print(f"Security handshake failed. Reason: {reason}")

    except ConnectionRefusedError:
        print(f"Connection refused. Is a VNC server running on {host}:{port}?")
    except Exception as e:
        print(f"An error occurred: {e}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python vnc_handshake_simulator.py <host> <port>")
        sys.exit(1)

    host = sys.argv[1]
    port = int(sys.argv[2])
    vnc_handshake(host, port)
