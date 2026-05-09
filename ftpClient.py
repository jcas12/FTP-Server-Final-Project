# ftpClient.py
#
# A custom FTP client implementation utilizing Python's raw socket module, 
# eschewing third-party libraries like ftplib to ensure original work.
# It manages dual-channel connections: a persistent control channel and dynamic 
# data channels for file operations.

import socket
import re
import os

class FTPClientApp:
    # Encapsulates all client-side logic, structured according to the design sketch:
    # User Input Handler, Command Formatter, Response Parser, and Data Transfer.
    
    def __init__(self, host, port=21):
        self.host = host
        self.port = port
        # Persistent socket for sending commands and receiving status codes
        self.control_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    def start(self):
        # Establishes the control connection to the server and executes 
        # the standard RFC 959 login sequence.
        
        self.control_socket.connect((self.host, self.port))
        print(self.get_response()) # Expecting "220 Service ready"
        
        # Gather credentials from user and send via control channel
        user = input("Username: ")
        self.send_command(f"USER {user}")
        print(self.get_response()) # Expecting "331 Password required"
        
        pwd = input("Password: ")
        self.send_command(f"PASS {pwd}")
        print(self.get_response()) # Expecting "230 Logged in"

    def send_command(self, cmd):
        # Command Formatter: Takes a string command, appends the RFC 959 
        # required carriage return and line feed (\r\n), and sends it.
        
        self.control_socket.sendall(f"{cmd}\r\n".encode('utf-8'))

    def get_response(self):
        # Response Parser: Listens on the control channel for server replies,
        # decodes the byte stream, and strips whitespace.
        
        return self.control_socket.recv(1024).decode('utf-8').strip()

    def open_passive_data_channel(self):
        # Requests passive mode (PASV) from the server, parses the resulting 
        # IP/Port string, and establishes a new TCP connection for data transfer.
        # Returns: socket: The newly connected data socket, or None if failed.
        
        self.send_command("PASV")
        response = self.get_response()
        print(response)

        if "227" not in response:
            print("Failed to enter passive mode.")
            return None

        # Parse the 227 response containing (h1,h2,h3,h4,p1,p2)
        match = re.search(r'\((\d+,\d+,\d+,\d+,\d+,\d+)\)', response)
        if not match:
            return None

        # Calculate IP and Port based on RFC 959 standard
        parts = match.group(1).split(',')
        ip = ".".join(parts[0:4])
        data_port = (int(parts[4]) * 256) + int(parts[5])

        # Open the secondary data channel to the calculated port
        data_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        data_socket.connect((ip, data_port))
        return data_socket

    def list_files(self):
        # Executes the LIST command to view directory contents.
        # Requires opening a passive data channel first.
        
        data_sock = self.open_passive_data_channel()
        if not data_sock: return
        
        self.send_command("LIST")
        print(self.get_response()) # Expecting "150 Opening data connection"
        
        # Receive directory listing over the data channel
        data = data_sock.recv(4096).decode('utf-8')
        print("\n--- Directory Contents ---")
        print(data if data else "(Empty Directory)")
        print("--------------------------\n")
        
        # Close data channel when complete, control channel remains open
        data_sock.close()
        print(self.get_response()) # Expecting "226 Transfer complete"

    def change_directory(self, folder):
        # Executes CWD command to navigate the directory tree.
        self.send_command(f"CWD {folder}")
        print(self.get_response())

    def make_directory(self, folder):
        # Executes MKD command to create new directories.
        self.send_command(f"MKD {folder}")
        print(self.get_response())

    def download_file(self, filename):
        # Executes the RETR command to download files.
        # Streams binary data over the passive channel to a local file.
        
        data_sock = self.open_passive_data_channel()
        if not data_sock: return

        self.send_command(f"RETR {filename}")
        response = self.get_response()
        print(response) 
        
        # Only attempt to read data if the server accepted the RETR request
        if "150" in response:
            with open(f"downloaded_{filename}", 'wb') as f:
                while True:
                    data = data_sock.recv(4096)
                    if not data:
                        break # EOF
                    f.write(data)
            print(f"File saved locally as downloaded_{filename}")
            
        data_sock.close()
        print(self.get_response()) # Expecting 226

    def upload_file(self, filename):
        # Executes the STOR command to upload files.
        # Reads a local file and streams it over the passive data channel.
        
        if not os.path.exists(filename):
            print("Local file does not exist.")
            return

        data_sock = self.open_passive_data_channel()
        if not data_sock: return

        # os.path.basename ensures we only send the filename, not the full local path
        self.send_command(f"STOR {os.path.basename(filename)}")
        print(self.get_response()) 

        with open(filename, 'rb') as f:
            data_sock.sendall(f.read())

        data_sock.close()
        print(self.get_response()) 
        
    def quit(self):
        # Terminates the session and closes the control socket.
        self.send_command("QUIT")
        print(self.get_response())
        self.control_socket.close()

def main():
    # Main execution loop acting as the User Input Handler.
    # Provides an interactive prompt mapping custom commands (e.g., 'get') 
    # to their RFC 959 equivalents (e.g., 'RETR').
    
    # Connect to local host on standard FTP port
    client = FTPClientApp('127.0.0.1', 21)
    client.start()

    while True:
        # Prompt user and split input into action and optional arguments
        cmd = input("ftp> ").strip().split(' ', 1)
        action = cmd[0].lower()
        arg = cmd[1] if len(cmd) > 1 else ""

        if action == 'ls':
            client.list_files()
        elif action == 'cd' and arg:
            client.change_directory(arg)
        elif action == 'mkdir' and arg:
            client.make_directory(arg)
        elif action == 'get' and arg:
            client.download_file(arg)
        elif action == 'put' and arg:
            client.upload_file(arg)
        elif action in ['quit', 'exit']:
            client.quit()
            break
        else:
            print("Commands: ls, cd <dir>, mkdir <dir>, get <file>, put <file>, quit")

if __name__ == "__main__":
    main()