from flask import Blueprint, jsonify, request

def create_process_blueprint(manager):
    bp = Blueprint('process_thread', __name__)

    @bp.post('/api/processes')
    def create_process():
        d=request.get_json(silent=True) or {}; name=d.get('name')
        if not isinstance(name,str) or not name.strip(): return jsonify(error='Process name is required'),400
        try: return jsonify(manager.create_process(name.strip(),int(d.get('priority',1)),int(d.get('memory',0)))),201
        except (ValueError,TypeError) as e: return jsonify(error=str(e)),400

    @bp.get('/api/processes')
    def processes(): return jsonify(processes=manager.get_all_processes())

    @bp.post('/api/processes/<int:pid>/threads')
    def create_thread(pid):
        d=request.get_json(silent=True) or {}; name=d.get('name')
        if not isinstance(name,str) or not name.strip(): return jsonify(error='Thread name is required'),400
        try: result=manager.create_thread(pid,name.strip(),float(d.get('burst_time',0)))
        except (ValueError,TypeError) as e: return jsonify(error=str(e)),400
        return (jsonify(result),201) if result else (jsonify(error='Process not found or terminated'),404)

    @bp.get('/api/threads')
    def threads(): return jsonify(threads=manager.get_all_threads())

    @bp.get('/api/threads/<int:tid>')
    def thread(tid):
        result=manager.get_thread(tid)
        return (jsonify(result),200) if result else (jsonify(error='Thread not found'),404)

    @bp.patch('/api/processes/<int:pid>/state')
    def process_state(pid): return _state_response(manager.change_process_state(pid,(request.get_json(silent=True) or {}).get('state')))

    @bp.patch('/api/threads/<int:tid>/state')
    def thread_state(tid): return _state_response(manager.change_thread_state(tid,(request.get_json(silent=True) or {}).get('state')))

    @bp.delete('/api/processes/<int:pid>')
    def terminate_process(pid):
        result=manager.terminate_process(pid)
        return (jsonify(message='Process terminated successfully',process=result),200) if result else (jsonify(error='Process not found'),404)

    @bp.delete('/api/threads/<int:tid>')
    def terminate_thread(tid):
        result=manager.terminate_thread(tid)
        return (jsonify(message='Thread terminated successfully',thread=result),200) if result else (jsonify(error='Thread not found'),404)

    @bp.post('/api/processes/<int:pid>/context-switch')
    def context_switch(pid):
        result=manager.context_switch(pid)
        if result is None: return jsonify(error='Process not found'),404
        return (jsonify(result),400) if 'error' in result else jsonify(result)

    @bp.get('/api/processes/current')
    def current():
        result=manager.get_current_process()
        return (jsonify(result),200) if result else (jsonify(message='No process is currently running'),404)
    return bp

def _state_response(result):
    if result is None: return jsonify(error='Object not found'),404
    if result is False: return jsonify(error='Invalid process state'),400
    return jsonify(result)
