from flask import Blueprint,jsonify,request
from deadlock.bankers import analyze

def create_deadlock_blueprint():
    bp=Blueprint('deadlock',__name__)
    @bp.post('/api/deadlock/analyze')
    def run():
        try: return jsonify(analyze(request.get_json(silent=True) or {}))
        except ValueError as e: return jsonify(error=str(e)),400
    return bp
