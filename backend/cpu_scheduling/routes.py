from flask import Blueprint,jsonify,request
from cpu_scheduling.algorithms import schedule

def create_cpu_blueprint():
    bp=Blueprint('cpu_scheduling',__name__)
    @bp.post('/api/cpu-scheduling/run')
    def run():
        try: return jsonify(schedule(request.get_json(silent=True) or {}))
        except ValueError as e: return jsonify(error=str(e)),400
    return bp
