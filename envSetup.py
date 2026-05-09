# This script servers one purpose, and that is to properly initialize the testing
# environment for the FTP server
# Due to system requirements, the server MUST maintain at MINIMUM 3 directories with 5 files each.
# The script will build the directory tree (/docs , /media , /data) and will populate the mock files
# shown in the design sketch we have in the master doc

import os 

def createServerEnvironment():
    # Creating this function so it could create the serverroot directory alongside the subdirectories.
    # Allowing to populate with empty mock files (purpose of the project) for testing RETR and LIST commands.
    base_dir = "server_root"

    # Dictionary map for the required directories to the specific file lists
    structure = {
        "docs": ["readme.txt", "rfc959_summary.txt", "install_guide.txt", "config.txt", "changelog.txt"],
        "media": ["image1.jpg", "image2.jpg", "video_sample.mp4", "audio_clip.mp3", "logo.png"],
        "data": ["report.csv", "measurements.csv", "users.json", "backup.txt", "settings.cfg"]
    }

    # Conditional for creation of the root direcctory
    if not os.path.exists(base_dir):
        os.mkdir(base_dir)
    
    # cREATE subdirectiries, populate with empty mock/test files
    for folder, files in structure.items():
        folder_path = os.path.join(base_dir , folder)
        if not os.path.exists(folder_path):
            os.mkdir(folder_path)
        
        for file_name in files:
            file_path = os.path.join(folder_path, file_name)
            
            #create A mock file with simple text content
            with open(file_path, 'w') as f:
                f.write(f"Team 1's mock content for {file_name}\n")

    print("The server env was created succesfully at ./server_root/")

if __name__ == "__main__":
    createServerEnvironment()