import shlex
class FileSystemShell:
    def __init__(self,disk): self.disk=disk
    def execute(self,command):
        try: parts=shlex.split(command)
        except ValueError as e: return {'ok':False,'output':str(e)}
        if not parts: return {'ok':False,'output':'Please enter a command.'}
        cmd=parts[0].lower()
        try:
            if cmd=='help': out='Commands: ls [path], df, mkdir <name> [parent], touch <name> [parent], cat <name>, write <name> <content>, rm <name>, rmdir <path>, tree [path]'
            elif cmd=='ls': out={'files':self.disk.list_files(),'directories':self.disk.list_directories()}
            elif cmd=='df': out=self.disk.get_status()
            elif cmd=='tree': out=self.disk.get_directory_tree(parts[1] if len(parts)>1 else 'root')
            elif cmd=='mkdir' and len(parts)>=2: out='Directory created.' if self.disk.create_directory(parts[1],parts[2] if len(parts)>2 else 'root') else 'Could not create directory.'
            elif cmd=='touch' and len(parts)>=2: out='File created.' if self.disk.create_file(parts[1],'',parts[2] if len(parts)>2 else 'root') else 'Could not create file.'
            elif cmd=='cat' and len(parts)>=2:
                content=self.disk.open_file(parts[1]); out=content if content is not None else 'File not found.'
            elif cmd=='write' and len(parts)>=3: out='File updated.' if self.disk.update_file(parts[1],' '.join(parts[2:])) else 'Could not update file.'
            elif cmd=='rm' and len(parts)>=2: out='File deleted.' if self.disk.remove_file(parts[1]) else 'File not found.'
            elif cmd=='rmdir' and len(parts)>=2: out='Directory removed.' if self.disk.remove_directory(parts[1]) else 'Directory not empty or not found.'
            else: out='Invalid command or arguments. Type help.'
            return {'ok':True,'output':out}
        except Exception as e: return {'ok':False,'output':str(e)}
