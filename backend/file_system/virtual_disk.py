class VirtualDisk:
    """In-memory FAT-style disk. Paths are stored as root/folder/file."""
    END=-2; FREE=-1; BLOCK_SIZE=100
    def __init__(self,total_blocks=100):
        self.total_blocks=total_blocks; self.blocks=[None]*total_blocks; self.fat=[self.FREE]*total_blocks
        self.directory={}; self.directories={'root':{'parent':None,'children':[],'files':[]}}
        self.read_count=self.write_count=self.delete_count=0
        self.log=[]; self._seq=0; self._quiet=False
    def _log(self,text):
        if self._quiet: return
        self._seq+=1; self.log.append({'seq':self._seq,'text':text}); del self.log[:-100]
    def get_chain(self,start):
        chain=[]; seen=set(); cur=start
        while isinstance(cur,int) and cur!=self.END and cur not in seen and 0<=cur<self.total_blocks and self.fat[cur]!=self.FREE:
            seen.add(cur); chain.append(cur); cur=self.fat[cur]
        return chain
    def get_file_table(self):
        table=[]
        for path in sorted(self.directory):
            start=self.directory[path]; chain=self.get_chain(start)
            size=sum(len(self.blocks[b] or '') for b in chain)
            table.append({'path':path,'start_block':start,'chain':chain,'size':size,'blocks_used':len(chain),'wasted_bytes':len(chain)*self.BLOCK_SIZE-size})
        return table
    def find_file_entry(self,name):
        for entry in self.get_file_table():
            if entry['path']==name or entry['path']=='root/'+name.strip('/'): return entry
        return None
    def _dir(self,path):
        path=(path or 'root').strip('/')
        if path in ('','.') : path='root'
        if path.startswith('root/'): return path
        return 'root' if path=='root' else 'root/'+path
    def _file(self,name,parent='root'):
        name=name.strip().strip('/')
        if '/' in name and (name=='root' or name.startswith('root/')): return name
        parent=self._dir(parent)
        return name if parent=='root' else parent+'/'+name
    def _parent_and_name(self,path):
        if '/' not in path: return 'root',path
        parent,name=path.rsplit('/',1); return (parent or 'root'),name
    def create_directory(self,dirname,parent='root'):
        parent=self._dir(parent); dirname=dirname.strip().strip('/')
        if parent not in self.directories or not dirname or '/' in dirname: return False
        path=f'{parent}/{dirname}'
        if path in self.directories or path in self.directory: return False
        self.directories[path]={'parent':parent,'children':[],'files':[]}; self.directories[parent]['children'].append(path)
        self._log(f'mkdir {path}: new directory entry created. Folders need no data blocks.'); return True
    def list_directories(self): return sorted(self.directories)
    def list_files(self): return sorted(self.directory)
    def get_directory_tree(self,path='root'):
        path=self._dir(path)
        if path not in self.directories: return None
        d=self.directories[path]
        return {'name':path.split('/')[-1],'path':path,'files':list(d['files']),'children':[self.get_directory_tree(x) for x in d['children']]}
    def allocate_blocks(self,data):
        data=str(data); count=max(1,(len(data)+self.BLOCK_SIZE-1)//self.BLOCK_SIZE)
        free=[i for i,v in enumerate(self.fat) if v==self.FREE]
        if len(free)<count: return None
        selected=free[:count]
        for n,b in enumerate(selected):
            self.blocks[b]=data[n*self.BLOCK_SIZE:(n+1)*self.BLOCK_SIZE]
            self.fat[b]=selected[n+1] if n+1<len(selected) else self.END; self.write_count+=1
        return selected
    def create_file(self,filename,data,parent='root'):
        parent=self._dir(parent); path=self._file(filename,parent)
        if parent not in self.directories or not path or path in self.directory: return False
        _,name=self._parent_and_name(path)
        if name in self.directories[parent]['files']: return False
        blocks=self.allocate_blocks(data)
        if blocks is None:
            self._log(f'create {path} FAILED: needs {max(1,(len(str(data))+self.BLOCK_SIZE-1)//self.BLOCK_SIZE)} block(s) but the disk is full.'); return False
        self.directory[path]=blocks[0]; self.directories[parent]['files'].append(name)
        chain=' \u2192 '.join(map(str,blocks))+' \u2192 END'
        self._log(f'create {path}: {len(str(data))} bytes need {len(blocks)} block(s). Took the first free blocks {blocks}; FAT chain {chain}; directory entry points to block {blocks[0]}.'); return True
    def read_file(self,start_block):
        if not isinstance(start_block,int) or not 0<=start_block<self.total_blocks or self.fat[start_block]==self.FREE: return None
        chunks=[]; current=start_block; visited=set()
        while current!=self.END:
            if current in visited or not 0<=current<self.total_blocks: return None
            visited.add(current); chunks.append(self.blocks[current] or ''); self.read_count+=1; current=self.fat[current]
        return ''.join(chunks)
    def open_file(self,filename,parent='root'):
        path=self._file(filename,parent)
        if path not in self.directory and filename in self.directory: path=filename
        if path not in self.directory: return None
        chain=self.get_chain(self.directory[path]); content=self.read_file(self.directory[path])
        if content is not None: self._log(f'read {path}: found start block {chain[0] if chain else "?"} in the directory, then followed the FAT chain {chain} ({len(chain)} block read(s)).')
        return content
    def delete_file(self,start_block):
        if not isinstance(start_block,int) or not 0<=start_block<self.total_blocks or self.fat[start_block]==self.FREE: return False
        current=start_block; visited=set()
        while current!=self.END:
            if current in visited or not 0<=current<self.total_blocks: return False
            visited.add(current); nxt=self.fat[current]; self.blocks[current]=None; self.fat[current]=self.FREE; self.delete_count+=1; current=nxt
        return True
    def remove_file(self,filename,parent='root'):
        path=self._file(filename,parent)
        if path not in self.directory and filename in self.directory: path=filename
        if path not in self.directory: return False
        start=self.directory[path]; chain=self.get_chain(start)
        if not self.delete_file(start): return False
        self._log(f'delete {path}: freed blocks {chain} (FAT entries set back to -1) and removed the directory entry. The old data stays in the blocks until they are reused.')
        del self.directory[path]; folder,name=self._parent_and_name(path)
        if folder in self.directories and name in self.directories[folder]['files']: self.directories[folder]['files'].remove(name)
        return True
    def update_file(self,filename,data,parent='root'):
        path=self._file(filename,parent)
        if path not in self.directory: return False
        old_chain=self.get_chain(self.directory[path]); self._quiet=True
        try:
            old=self.open_file(path)
            if not self.remove_file(path): return False
            folder,_=self._parent_and_name(path)
            if self.create_file(path,data,folder): ok=True
            else: self.create_file(path,old,folder); ok=False
        finally: self._quiet=False
        if ok: self._log(f'write {path}: {len(str(data))} bytes. Old blocks {old_chain} were freed and the new data went into blocks {self.get_chain(self.directory[path])}.')
        else: self._log(f'write {path} FAILED: not enough free blocks. The original file was restored.')
        return ok
    def get_file_info(self,filename,parent='root'):
        path=self._file(filename,parent)
        if path not in self.directory and filename in self.directory: path=filename
        if path not in self.directory: return None
        content=self.open_file(path); blocks=0; cur=self.directory[path]; seen=set()
        while cur!=self.END and cur not in seen and 0<=cur<self.total_blocks: seen.add(cur); blocks+=1; cur=self.fat[cur]
        return {'filename':path,'start_block':self.directory[path],'file_size':len(content or ''),'blocks_used':blocks}
    def remove_directory(self,path):
        path=self._dir(path)
        if path=='root' or path not in self.directories: return False
        d=self.directories[path]
        if d['children'] or d['files']: return False
        parent=d['parent']; self.directories[parent]['children'].remove(path); del self.directories[path]
        self._log(f'rmdir {path}: empty directory removed.'); return True
    def get_status(self):
        used=sum(x!=self.FREE for x in self.fat)
        table=self.get_file_table()
        return {'total_blocks':self.total_blocks,'used_blocks':used,'free_blocks':self.total_blocks-used,'fat':list(self.fat),'blocks':list(self.blocks),'read_operations':self.read_count,'write_operations':self.write_count,'delete_operations':self.delete_count,'block_size':self.BLOCK_SIZE,'file_table':table,'internal_fragmentation':sum(e['wasted_bytes'] for e in table),'log':list(reversed(self.log[-40:]))}
