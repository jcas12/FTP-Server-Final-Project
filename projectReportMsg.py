# projectReportMsg.py
#
# This script serves as an executable annex to the final written report. 
# It fulfills the rubric requirements by detailing the Engineering Design Process,
# including alternative solutions considered, the final selected solution, 
# and the specific work performed by each team member.

def print_separator(title):
    # Utility function to print clean section headers.
    print(f"\n{'='*60}")
    print(f" {title.upper()} ".center(60, '='))
    print(f"{'='*60}\n")

def print_thought_process():
    # Outputs the team's engineering design process, detailing the 
    # alternatives evaluated and the justification for the final choice.
    # Data sourced directly from MasterDoc Sections II and III.
    
    print_separator("Engineering Design Process: Thought Process")
    
    print("ALTERNATIVE SOLUTIONS CONSIDERED:\n")
    print("Alternative 1: Python's Built-in ftplib Module")
    print("- Pros: Reduces development time; handles connection management and parsing.")
    print("- Cons: Only covers the client side. Abstracts protocol-level logic, conflicting "
          "with the educational objective of understanding RFC 959.\n")
          
    print("Alternative 2: pyftpdlib Third-Party Library")
    print("- Pros: Provides a fully functional server with minimal configuration.")
    print("- Cons: Solves the problem in its entirety automatically, leaving no original "
          "design decisions to document, violating the project requirements.\n")

    print("FINAL SOLUTION SELECTED:\n")
    print("Raw Socket Implementation Using Python's Standard Library")
    print("We decided to build both the client and the server from scratch using only "
          "Python's standard 'socket', 'threading', and 'os' modules. No third-party "
          "libraries were used.\n")
          
    print("Reasoning:")
    print("This approach forces us to work with the FTP protocol directly. We had to read "
          "and understand RFC 959 to handle every command, response code, and file transfer "
          "manually. Python was the natural choice because its socket "
          "module provides everything needed for TCP connections, threading handles concurrent "
          "clients, and os handles file system operations smoothly.")

def print_contributions():
    # Outputs the specific work undertaken by each team member alongside 
    # a final thank-you message to the professor.
    
    print_separator("Team Contributions & Acknowledgements")

    # Brief but specific task assignments to satisfy the rubric
    print("What did we all do for the coding section of the project?")
    print("Julio Cuello (#138525): Handled environment setup and passive data logic.")
    print("Luis Adorno (#158759): Developed client-side UI and server navigation commands.")
    print("Ricardo A. Abrams Cortes (#132510): Managed multithreading and system architecture.\n")

    # The team's custom sign-off message
    print("This project couldn't have been possible without our constant communication")
    print("and presenting wild ideas. We are very grateful for each other and also")
    print("very grateful for you, professor.\n")
    
    print("Thank you for this trimester, and have a good rest of summer!\n")


if __name__ == "__main__":
    print("\n" + "*"*60)
    print(" FTP CLIENT/SERVER PROJECT - DOCUMENTATION SCRIPT ".center(60, '*'))
    print("*"*60)
    
    print_thought_process()
    print_contributions()
    
    print("\nEnd of documentation report.")