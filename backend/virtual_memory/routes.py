from flask import Blueprint,jsonify,request
from virtual_memory.paging import simulate

def create_virtual_memory_blueprint():
    bp=Blueprint('virtual_memory',__name__)
    @bp.post('/api/virtual-memory/simulate')
    def run():
        try: return jsonify(simulate(request.get_json(silent=True) or {}))
        except ValueError as e: return jsonify(error=str(e)),400
    return bp
