from flask import Blueprint,jsonify,request
from file_system.shell import FileSystemShell

def create_file_system_blueprint(disk):
    bp=Blueprint('file_system',__name__); shell=FileSystemShell(disk)
    @bp.get('/api/file-system/status')
    def status():
        result=disk.get_status(); result['files']=disk.list_files(); result['directories']=disk.list_directories(); result['tree']=disk.get_directory_tree(); return jsonify(result)
    @bp.get('/api/file-system/files')
    def files(): return jsonify(files=disk.list_files())
    @bp.post('/api/file-system/files')
    def create_file():
        d=request.get_json(silent=True) or {}; name=d.get('filename'); content=d.get('content'); parent=d.get('parent','root')
        if not isinstance(name,str) or not name.strip(): return jsonify(error='Filename is required'),400
        if not isinstance(content,str): return jsonify(error='File content must be text'),400
        if not disk.create_file(name.strip(),content,parent): return jsonify(error='File exists, directory not found, or disk is full'),409
        return jsonify(message='File created successfully',filename=name,parent=parent),201
    @bp.get('/api/file-system/files/<path:filename>')
    def open_file(filename):
        content=disk.open_file(filename)
        return (jsonify(filename=filename,content=content),200) if content is not None else (jsonify(error='File not found'),404)
    @bp.put('/api/file-system/files/<path:filename>')
    def update_file(filename):
        d=request.get_json(silent=True) or {}; content=d.get('content')
        if not isinstance(content,str): return jsonify(error='Content must be text'),400
        if not disk.update_file(filename,content): return jsonify(error='File not found or insufficient disk space'),404
        return jsonify(message='File updated',filename=filename)
    @bp.delete('/api/file-system/files/<path:filename>')
    def delete_file(filename):
        if not disk.remove_file(filename): return jsonify(error='File not found'),404
        return jsonify(message='File deleted successfully',filename=filename)
    @bp.get('/api/file-system/files/<path:filename>/info')
    def info(filename):
        result=disk.get_file_info(filename)
        return (jsonify(result),200) if result else (jsonify(error='File not found'),404)
    @bp.get('/api/file-system/directories')
    def directories(): return jsonify(directories=disk.list_directories())
    @bp.post('/api/file-system/directories')
    def create_directory():
        d=request.get_json(silent=True) or {}; name=d.get('name'); parent=d.get('parent','root')
        if not isinstance(name,str) or not name.strip(): return jsonify(error='Directory name is required'),400
        if not disk.create_directory(name.strip(),parent): return jsonify(error='Directory exists or parent directory not found'),409
        return jsonify(message='Directory created',name=name,parent=parent),201
    @bp.delete('/api/file-system/directories/<path:dirname>')
    def delete_directory(dirname):
        if not disk.remove_directory(dirname): return jsonify(error='Directory not found or not empty'),409
        return jsonify(message='Directory removed',path=dirname)
    @bp.get('/api/file-system/tree')
    def tree():
        result=disk.get_directory_tree(request.args.get('path','root'))
        return (jsonify(result),200) if result else (jsonify(error='Directory not found'),404)
    @bp.post('/api/file-system/command')
    def command():
        text=(request.get_json(silent=True) or {}).get('command','')
        if not isinstance(text,str): return jsonify(error='Command must be text'),400
        result=shell.execute(text); return jsonify(result)
    return bp
