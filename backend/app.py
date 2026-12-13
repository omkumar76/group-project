from flask import Flask, jsonify
from flask_cors import CORS
from process_thread.routes import create_process_blueprint
from synchronization.routes import create_synchronization_blueprint
from file_system.routes import create_file_system_blueprint
from cpu_scheduling.routes import create_cpu_blueprint
from deadlock.routes import create_deadlock_blueprint
from memory_management.routes import create_memory_blueprint
from virtual_memory.routes import create_virtual_memory_blueprint
from process_thread.process_manager import ProcessManager
from file_system.virtual_disk import VirtualDisk
from synchronization.state import create_sync_state


def create_app():
    app = Flask(__name__)
    CORS(app)

    process_manager = ProcessManager()
    virtual_disk = VirtualDisk(total_blocks=100)
    sync_state = create_sync_state()

    app.register_blueprint(create_process_blueprint(process_manager))
    app.register_blueprint(create_synchronization_blueprint(sync_state))
    app.register_blueprint(create_file_system_blueprint(virtual_disk))
    app.register_blueprint(create_cpu_blueprint())
    app.register_blueprint(create_deadlock_blueprint())
    app.register_blueprint(create_memory_blueprint())
    app.register_blueprint(create_virtual_memory_blueprint())

    @app.get('/')
    def home():
        return jsonify({
            'message': 'Operating System Simulator Backend Running',
            'modules': ['process-thread', 'cpu-scheduling', 'synchronization',
                        'deadlock', 'memory-management', 'virtual-memory', 'file-system']
        })

    @app.get('/api/health')
    def health():
        return jsonify({'status': 'ok'})

    return app


app = create_app()

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True, threaded=True)
