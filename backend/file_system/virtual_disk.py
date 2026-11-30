
class VirtualDisk:
    def __init__(self, total_blocks=100):
        self.total_blocks = total_blocks
        self.blocks = [None] * total_blocks
        self.fat = [-1] * total_blocks
        self.directory = {}
        self.directories = {"root"}

    def create_directory(self, dirname):
        if dirname in self.directory or dirname in self.directories:
            return False

        self.directories.add(dirname)
        return True
    def list_directories(self):
        return sorted(self.directories)

    def allocate_blocks(self, data):
        required_blocks = max(1, (len(data) + 99) // 100)

        free_blocks = [
            i for i in range(self.total_blocks)
            if self.fat[i] == -1
        ]

        if len(free_blocks) < required_blocks:
            return None

        allocated = free_blocks[:required_blocks]

        for i, block in enumerate(allocated):
            start = i * 100
            self.blocks[block] = data[start:start + 100]

            if i < len(allocated) - 1:
                self.fat[block] = allocated[i + 1]
            else:
                self.fat[block] = -2

        return allocated

    def create_file(self, filename, data):
        if filename in self.directory:
            return False

        allocated = self.allocate_blocks(data)

        if allocated is None:
            return False

        self.directory[filename] = allocated[0]
        return True
    def open_file(self, filename):
        if filename not in self.directory:
            return None

        start_block = self.directory[filename]

        return self.read_file(start_block)
    def remove_file(self, filename):
        if filename not in self.directory:
            return False

        start_block = self.directory[filename]

        if self.delete_file(start_block):
           del self.directory[filename]
        return True

        return False
    def list_files(self):
        return list(self.directory.keys())
    

    def get_file_info(self, filename):
        if filename not in self.directory:
            return None

        start_block = self.directory[filename]
        content = self.read_file(start_block)

        block_count = 0
        current = start_block

        while current != -2:
            block_count += 1
            current = self.fat[current]
        return {
            "filename": filename,
            "start_block": start_block,
            "file_size": len(content),
            "blocks_used": block_count
        }

    def read_file(self, start_block):
        if start_block < 0 or start_block >= self.total_blocks:
            return None

        if self.fat[start_block] == -1:
            return None

        result = []
        current = start_block

        while current != -2:
            result.append(self.blocks[current])
            current = self.fat[current]

        return "".join(result)

    def delete_file(self, start_block):
        if start_block < 0 or start_block >= self.total_blocks:
            return False

        if self.fat[start_block] == -1:
            return False

        current = start_block

        while current != -2:
            next_block = self.fat[current]
            self.blocks[current] = None
            self.fat[current] = -1
            current = next_block

        return True

    def get_status(self):
        used = sum(1 for entry in self.fat if entry != -1)

        return {
            "total_blocks": self.total_blocks,
            "used_blocks": used,
            "free_blocks": self.total_blocks - used,
            "fat": self.fat,
            "blocks": self.blocks
        }
