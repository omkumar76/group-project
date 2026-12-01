
class FileSystemShell:

    def __init__(self, disk):
        self.disk = disk

    def execute(self, command):
        parts = command.strip().split()

        if not parts:
            return "Please enter a command."

        cmd = parts[0]

        if cmd == "ls":
            return self.ls()

        elif cmd == "df":
            return self.df()

        elif cmd == "mkdir":
            if len(parts) < 2:
                return "Usage: mkdir <directory_name>"
            return self.mkdir(parts[1])

        elif cmd == "touch":
            if len(parts) < 2:
                return "Usage: touch <filename>"
            return self.touch(parts[1])

        elif cmd == "cat":
            if len(parts) < 2:
                return "Usage: cat <filename>"
            return self.cat(parts[1])

        elif cmd == "rm":
            if len(parts) < 2:
                return "Usage: rm <filename>"
            return self.rm(parts[1])

        elif cmd == "write":
            if len(parts) < 3:
                return "Usage: write <filename> <content>"

            filename = parts[1]
            content = " ".join(parts[2:])
            return self.write(filename, content)

        else:
            return f"Unknown command: {cmd}"

    # List files and directories
    def ls(self):
        return {
            "files": self.disk.list_files(),
            "directories": self.disk.list_directories()
        }

    # Display disk storage information
    def df(self):
        return self.disk.get_status()

    # Create a directory
    def mkdir(self, dirname):
        if self.disk.create_directory(dirname):
            return f"Directory '{dirname}' created successfully."

        return f"Directory '{dirname}' already exists."

    # Create an empty file
    def touch(self, filename):
        if self.disk.create_file(filename, ""):
            return f"File '{filename}' created successfully."

        return (
            f"Could not create '{filename}'. "
            "File may already exist or disk is full."
        )

    # Display file contents
    def cat(self, filename):
        content = self.disk.open_file(filename)

        if content is None:
            return f"File '{filename}' not found."

        return content

    # Delete a file
    def rm(self, filename):
        if self.disk.remove_file(filename):
            return f"File '{filename}' deleted successfully."

        return f"File '{filename}' not found."

    # Write content into an existing file
    def write(self, filename, content):
        if filename not in self.disk.directory:
            return f"File '{filename}' not found."

        # Save the original content before replacing it
        old_content = self.disk.open_file(filename)

        if not self.disk.remove_file(filename):
            return "Could not update the file."

        if self.disk.create_file(filename, content):
            return f"Content written to '{filename}' successfully."

        # Restore original content if the new content cannot fit
        self.disk.create_file(filename, old_content)
        return "Could not write content. Disk may be full."
