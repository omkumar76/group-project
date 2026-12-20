import threading
from flask import Blueprint, jsonify, request
def create_synchronization_blueprint(s):
    bp = Blueprint("synchronization", __name__)
    pc, rw, dp, sb = s["pc"], s["rw"], s["dp"], s["sb"]
    counters = s["counters"]

    @bp.get("/api/producer-consumer/status")
    def pc_status():
        with pc.mutex:
            return jsonify(
                buffer=list(pc.buffer),
                capacity=pc.capacity,
                empty_slots=pc.capacity - len(pc.buffer),
                full_slots=len(pc.buffer),
                mutex_locked=pc.mutex.locked(),
                log=list(pc.log),
            )

    @bp.post("/api/producer-consumer/produce")
    def produce():
        item = (request.get_json(silent=True) or {}).get("item")
        if item is None or str(item).strip() == "":
            return jsonify(error="Item is required"), 400
        if not pc.empty.acquire(blocking=False):
            return jsonify(error="Buffer is full"), 409
        with pc.mutex:
            pc.buffer.append(item)
            pc.log.append(
                {
                    "action": "produce",
                    "item": item,
                    "buffer": list(pc.buffer),
                    "message": f"Producer produced: {item}",
                }
            )
        pc.full.release()
        return jsonify(
            message=f"Item {item} produced successfully", buffer=list(pc.buffer)
        )

    @bp.post("/api/producer-consumer/consume")
    def consume():
        if not pc.full.acquire(blocking=False):
            return jsonify(error="Buffer is empty"), 409
        with pc.mutex:
            item = pc.buffer.popleft()
            pc.log.append(
                {
                    "action": "consume",
                    "item": item,
                    "buffer": list(pc.buffer),
                    "message": f"Consumer consumed: {item}",
                }
            )
        pc.empty.release()
        return jsonify(
            message=f"Item {item} consumed successfully",
            item=item,
            buffer=list(pc.buffer),
        )

    @bp.get("/api/readers-writers/status")
    def rw_status():
        with rw.condition:
            return jsonify(
                shared_data=rw.shared_data,
                active_readers=rw.active_readers,
                waiting_readers=rw.waiting_readers,
                waiting_writers=rw.waiting_writers,
                writer_active=rw.writer_active,
                read_count=rw.read_count,
                log=list(rw.log),
            )

    @bp.post("/api/readers-writers/reader")
    def reader():
        counters["reader"] += 1
        rid = counters["reader"]
        threading.Thread(target=rw.start_read, args=(rid,), daemon=True).start()
        return jsonify(message=f"Reader {rid} started", reader_id=rid), 202

    @bp.post("/api/readers-writers/writer")
    def writer():
        data = (request.get_json(silent=True) or {}).get("data")
        if data is None or str(data).strip() == "":
            return jsonify(error="Please provide data to write"), 400
        counters["writer"] += 1
        wid = counters["writer"]
        threading.Thread(
            target=rw.start_write, args=(wid, str(data)), daemon=True
        ).start()
        return jsonify(message=f"Writer {wid} started", writer_id=wid), 202

    @bp.get("/api/dining-philosophers/status")
    def dp_status():
        with dp.mutex:
            return jsonify(
                total_philosophers=dp.total, states=list(dp.states), log=list(dp.log)
            )

    @bp.post("/api/dining-philosophers/dine")
    def dine():
        try:
            pid = int((request.get_json(silent=True) or {}).get("philosopher_id"))
        except (TypeError, ValueError):
            return jsonify(error="Valid philosopher_id is required"), 400
        if not 0 <= pid < dp.total:
            return jsonify(error="Invalid philosopher ID"), 400
        threading.Thread(target=dp.dine, args=(pid,), daemon=True).start()
        return jsonify(message=f"Philosopher {pid+1} started dining"), 202

    @bp.get("/api/sleeping-barber/status")
    def barber_status():
        with sb.mutex:
            return jsonify(
                waiting_chairs=sb.waiting_chairs,
                waiting_customers=list(sb.customers),
                barber_status="Sleeping" if sb.barber_sleeping else "Working",
                current_customer=sb.current_customer,
                log=list(sb.log),
            )

    @bp.post("/api/sleeping-barber/customer")
    def customer():
        counters["customer"] += 1
        cid = counters["customer"]
        threading.Thread(target=sb.arrive, args=(cid,), daemon=True).start()
        return jsonify(message=f"Customer {cid} arrived", customer_id=cid), 202

    return bp
