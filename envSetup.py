# This script servers one purpose, and that is to properly initialize the testing
# environment for the FTP server
# Due to system requirements, the server MUST maintain at MINIMUM 3 directories with 5 files each.
# The script will build the directory tree (/docs , /media , /data) and will populate the mock files
# shown in the design sketch we have in the master doc

import os 

def createServerEnvironment():
    