# ftpServer.py
#
# A multithreaded FTP server built entirely from scratch using Python's 
# built-in modules, fulfilling the requirement for original code.
# It listens on TCP port 21 for control connections and dynamically assigns 
# ephemeral ports for passive data transfers.

import socket
import threading
import os

# --- Server Configuration ---
HOST = '127.0.0.1'
PORT = 21 # RFC 959 default port for FTP control connections
SERVER_ROOT = os.path.abspath('server_root')

class FTPWorkerThread(threading.Thread):
    # A worker thread assigned to handle a single client's session.
    # This fulfills the 'Thread per client' design requirement.
    
    def __init__(self, control_conn, client_addr):
        super().__init__()
        self.control_conn = control_conn  # The TCP socket for commands/responses
        self.client_addr = client_addr    # Tuple containing client IP and Port
        self.cwd = SERVER_ROOT            # Current Working Directory defaults to root
        self.pasv_socket = None           # Placeholder for the data channel socket

    def run(self):
        # The main loop for the thread. It continuously listens for incoming
        # commands over the control channel until the client disconnects.
        
        print(f"[+] New connection from {self.client_addr}")
        # Send the standard initial greeting to the client
        self.send_response("220 Service ready")
        
        while True:
            try:
                # Receive up to 1024 bytes, decode to string, and strip whitespace
                data = self.control_conn.recv(1024).decode('utf-8').strip()
                if not data:
                    break # Client closed connection
                
                print(f"[{self.client_addr[1]}] CMD: {data}")
                
                # Pass the raw command string to the command processor
                if not self.process_command(data):
                    break # 'process_command' returns False if QUIT is received
                    
            except Exception as e:
                print(f"[-] Error with {self.client_addr}: {e}")
                break
                
        # Clean up the control connection when the loop exits
        self.control_conn.close()
        print(f"[-] Connection closed for {self.client_addr}")

    def send_response(self, msg):
        # Formats and sends a standard FTP response code and message over 
        # the control connection, adhering strictly to RFC 959 framing (\r\n).
        
        self.control_conn.sendall(f"{msg}\r\n".encode('utf-8'))

    def process_command(self, req):
        # Parses the client's request and routes it to the appropriate FTP logic.
        # Acts as the 'Command processor' defined in the sketch.
        # Returns: bool: True to keep connection open, False if QUIT is received.
        
        # Split command into the action (e.g., 'RETR') and argument (e.g., 'file.txt')
        parts = req.split(' ', 1)
        cmd = parts[0].upper()
        arg = parts[1] if len(parts) > 1 else ""

        # --- Authentication Commands ---
        if cmd == 'USER':
            self.send_response("331 Password required")
        elif cmd == 'PASS':
            self.send_response("230 Logged in")
            
        # --- Navigation Commands ---
        elif cmd == 'CWD':
            # Resolve absolute path to prevent directory traversal attacks
            target_dir = os.path.abspath(os.path.join(self.cwd, arg))
            
            # Ensure the client cannot navigate above the server root
            if target_dir.startswith(SERVER_ROOT) and os.path.isdir(target_dir):
                self.cwd = target_dir
                self.send_response("250 Directory successfully changed.")
            else:
                self.send_response("550 Failed to change directory.")
                
        # --- Passive Mode Initialization ---
        elif cmd == 'PASV':
            # Create a new socket for the upcoming data transfer
            self.pasv_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            # Binding to port 0 tells the OS to assign a random ephemeral port
            self.pasv_socket.bind((HOST, 0)) 
            self.pasv_socket.listen(1)
            
            ip, port = self.pasv_socket.getsockname()
            
            # RFC 959 requires the IP and Port to be formatted as h1,h2,h3,h4,p1,p2
            # Port math: Port = (p1 * 256) + p2
            p1, p2 = port // 256, port % 256
            ip_formatted = ip.replace('.', ',')
            
            self.send_response(f"227 Entering passive mode ({ip_formatted},{p1},{p2})")

        # --- Data Transfer Commands ---
        elif cmd == 'LIST':
            self.send_response("150 Opening data connection")
            # Wait for client to connect to the passive port
            data_conn, _ = self.pasv_socket.accept()
            
            # Retrieve directory contents utilizing Python's os module
            files = "\n".join(os.listdir(self.cwd))
            if files:
                data_conn.sendall(files.encode('utf-8'))
                
            data_conn.close()
            self.pasv_socket.close()
            self.send_response("226 Transfer complete")

        elif cmd == 'RETR': # File Download
            file_path = os.path.join(self.cwd, arg)
            if not os.path.isfile(file_path):
                self.send_response("550 File not found.")
                return True
                
            self.send_response("150 Opening data connection")
            data_conn, _ = self.pasv_socket.accept()
            
            # Open file in binary read mode and stream to client
            with open(file_path, 'rb') as f:
                data_conn.sendall(f.read())
                
            data_conn.close()
            self.pasv_socket.close()
            self.send_response("226 Transfer complete")

        elif cmd == 'STOR': # File Upload
            file_path = os.path.join(self.cwd, arg)
            self.send_response("150 Opening data connection")
            data_conn, _ = self.pasv_socket.accept()
            
            # Open file in binary write mode and stream from client
            with open(file_path, 'wb') as f:
                while True:
                    file_data = data_conn.recv(4096)
                    if not file_data:
                        break # EOF reached
                    f.write(file_data)
                    
            data_conn.close()
            self.pasv_socket.close()
            self.send_response("226 Transfer complete")

        elif cmd == 'MKD': # Make Directory
            target_dir = os.path.abspath(os.path.join(self.cwd, arg))
            # Security check: ensure new directory is within server bounds
            if target_dir.startswith(SERVER_ROOT):
                try:
                    os.mkdir(target_dir)
                    self.send_response("257 Directory created.")
                except FileExistsError:
                    self.send_response("550 Directory already exists.")
            else:
                self.send_response("550 Access denied.")

        elif cmd == 'QUIT':
            self.send_response("221 Bye")
            return False # Signal the run loop to terminate
            
        else:
            self.send_response("500 Command not recognized.")
            
        return True # Keep loop running by default

def start_server():
    # Initializes the server, binds it to Port 21, and enters an infinite
    # loop to accept incoming client connections.
    
    if not os.path.exists(SERVER_ROOT):
        print(f"Error: Server root '{SERVER_ROOT}' not found. Run envSetup.py first.")
        return

    # Create the main server socket using IPv4 (AF_INET) and TCP (SOCK_STREAM)
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    # Allow the port to be reused immediately after server restarts
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    # Bind to host and Port 21 (requires main thread)
    server_socket.bind((HOST, PORT)) 
    server_socket.listen(5) # Allow a backlog of 5 pending connections
    print(f"[*] FTP Server listening on {HOST}:{PORT}")

    try:
        while True:
            # Block and wait for a client to connect
            conn, addr = server_socket.accept()
            
            # Spin up a new thread for the client, passing the connection object
            worker = FTPWorkerThread(conn, addr)
            worker.start()
    except KeyboardInterrupt:
        # Graceful shutdown on Ctrl+C
        print("\n[*] Shutting down server.")
    finally:
        server_socket.close()

if __name__ == "__main__":
    start_server()