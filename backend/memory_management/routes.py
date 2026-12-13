from flask import Blueprint,jsonify,request
from memory_management.allocator import allocate

def create_memory_blueprint():
    bp=Blueprint('memory_management',__name__)
    @bp.post('/api/memory-management/allocate')
    def run():
        try: return jsonify(allocate(request.get_json(silent=True) or {}))
        except ValueError as e: return jsonify(error=str(e)),400
    return bp
