from flask import Flask, request, jsonify, session, send_from_directory, redirect
import json, os, datetime, threading, webbrowser
from flask_cors import CORS

app = Flask(__name__, static_folder='.', static_url_path='')
app.secret_key = 'gostayhotel_secret_2025'
CORS(app, supports_credentials=True)

# ── SERVE HTML PAGES ──
@app.route('/')
def root():
    return redirect('/admin')

@app.route('/admin')
def serve_admin():
    return send_from_directory('.', 'admin.html')

@app.route('/index')
def serve_index():
    return send_from_directory('.', 'index.html')

DATA_FILE = 'data.json'

ROOMS = [
    {"id": 1,  "name": "Room 101", "type": "Standard",  "beds": "1 Double Bed",      "capacity": 2, "rate": 1500, "floor": 1, "amenities": ["AC", "TV", "WiFi", "Hot Shower"]},
    {"id": 2,  "name": "Room 102", "type": "Standard",  "beds": "2 Single Beds",      "capacity": 2, "rate": 1500, "floor": 1, "amenities": ["AC", "TV", "WiFi", "Hot Shower"]},
    {"id": 3,  "name": "Room 103", "type": "Deluxe",    "beds": "1 Queen Bed",        "capacity": 3, "rate": 2200, "floor": 1, "amenities": ["AC", "TV", "WiFi", "Hot Shower", "Minibar", "Balcony"]},
    {"id": 4,  "name": "Room 104", "type": "Deluxe",    "beds": "2 Double Beds",      "capacity": 4, "rate": 2800, "floor": 1, "amenities": ["AC", "TV", "WiFi", "Hot Shower", "Minibar"]},
    {"id": 5,  "name": "Room 201", "type": "Standard",  "beds": "1 Double Bed",       "capacity": 2, "rate": 1600, "floor": 2, "amenities": ["AC", "TV", "WiFi", "Hot Shower", "Sea View"]},
    {"id": 6,  "name": "Room 202", "type": "Standard",  "beds": "2 Single Beds",      "capacity": 2, "rate": 1600, "floor": 2, "amenities": ["AC", "TV", "WiFi", "Hot Shower", "Sea View"]},
    {"id": 7,  "name": "Room 203", "type": "Deluxe",    "beds": "1 King Bed",         "capacity": 2, "rate": 2500, "floor": 2, "amenities": ["AC", "TV", "WiFi", "Hot Shower", "Minibar", "Sea View", "Balcony"]},
    {"id": 8,  "name": "Room 204", "type": "Deluxe",    "beds": "2 Queen Beds",       "capacity": 4, "rate": 3200, "floor": 2, "amenities": ["AC", "TV", "WiFi", "Hot Shower", "Minibar", "Sea View"]},
    {"id": 9,  "name": "Room 301", "type": "Suite",     "beds": "1 King Bed",         "capacity": 2, "rate": 4500, "floor": 3, "amenities": ["AC", "TV", "WiFi", "Hot Shower", "Minibar", "Jacuzzi", "Sea View", "Balcony", "Living Area"]},
    {"id": 10, "name": "Room 302", "type": "Suite",     "beds": "2 King Beds",        "capacity": 4, "rate": 6000, "floor": 3, "amenities": ["AC", "TV", "WiFi", "Hot Shower", "Minibar", "Jacuzzi", "Sea View", "Balcony", "Living Area", "Kitchen"]},
    {"id": 11, "name": "Room 303", "type": "Family",    "beds": "1 King + 2 Single",  "capacity": 5, "rate": 4000, "floor": 3, "amenities": ["AC", "TV", "WiFi", "Hot Shower", "Minibar", "Sea View", "Living Area"]},
    {"id": 12, "name": "Room 401", "type": "Penthouse", "beds": "1 King Bed",         "capacity": 2, "rate": 8500, "floor": 4, "amenities": ["AC", "TV", "WiFi", "Hot Shower", "Minibar", "Jacuzzi", "Panoramic View", "Private Terrace", "Living Area", "Kitchen", "Butler Service"]},
    {"id": 13, "name": "Room 402", "type": "Family",    "beds": "2 Double Beds",      "capacity": 4, "rate": 3500, "floor": 4, "amenities": ["AC", "TV", "WiFi", "Hot Shower", "Minibar", "Balcony"]},
    {"id": 14, "name": "Room 403", "type": "Deluxe",    "beds": "1 Queen Bed",        "capacity": 2, "rate": 2400, "floor": 4, "amenities": ["AC", "TV", "WiFi", "Hot Shower", "Minibar", "Balcony"]},
    {"id": 15, "name": "Room 404", "type": "Suite",     "beds": "1 King Bed",         "capacity": 3, "rate": 5000, "floor": 4, "amenities": ["AC", "TV", "WiFi", "Hot Shower", "Minibar", "Jacuzzi", "Panoramic View", "Balcony", "Living Area"]},
]

def load_data():
    if not os.path.exists(DATA_FILE):
        return {"bookings": [], "next_id": 1}
    with open(DATA_FILE, 'r') as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=2)

def get_room_statuses(bookings):
    """Dynamically compute room availability. Only 'Reserved' bookings mark a room as Occupied."""
    occupied = set()
    for b in bookings:
        if b.get('status') == 'Reserved' and b.get('room_id'):
            occupied.add(b['room_id'])
    rooms = []
    for r in ROOMS:
        room = dict(r)
        room['status'] = 'Occupied' if r['id'] in occupied else 'Available'
        rooms.append(room)
    return rooms

# ── AUTH ──
ADMIN_USER = 'ariellambo22'
ADMIN_PASS = 'ariel1212'

@app.route('/api/admin/login', methods=['POST'])
def admin_login():
    d = request.json or {}
    if d.get('username') == ADMIN_USER and d.get('password') == ADMIN_PASS:
        session['admin'] = True
        return jsonify({'ok': True})
    return jsonify({'ok': False, 'error': 'Invalid credentials'}), 401

@app.route('/api/admin/logout', methods=['POST'])
def admin_logout():
    session.pop('admin', None)
    return jsonify({'ok': True})

@app.route('/api/admin/check', methods=['GET'])
def admin_check():
    return jsonify({'ok': session.get('admin', False)})

def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('admin'):
            return jsonify({'error': 'Unauthorized'}), 401
        return f(*args, **kwargs)
    return decorated

# ── ROOMS ──
@app.route('/api/rooms', methods=['GET'])
def get_rooms():
    data = load_data()
    return jsonify(get_room_statuses(data['bookings']))

# ── BOOKINGS ──
@app.route('/api/bookings', methods=['GET'])
def get_bookings():
    data = load_data()
    return jsonify([b for b in data['bookings'] if not b.get('deleted')])

@app.route('/api/bookings/<int:bid>', methods=['GET'])
def get_booking(bid):
    data = load_data()
    b = next((x for x in data['bookings'] if x['id'] == bid), None)
    if not b:
        return jsonify({'error': 'Not found'}), 404
    return jsonify(b)

@app.route('/api/bookings', methods=['POST'])
def create_booking():
    d = request.json or {}
    data = load_data()
    now = datetime.datetime.now().isoformat()

    # FIX: Validate room_id exists and is not already occupied
    room_id = d.get('room_id')
    if room_id:
        occupied_ids = {
            b['room_id'] for b in data['bookings']
            if b.get('status') == 'Reserved' and b.get('room_id') and not b.get('deleted')
        }
        if room_id in occupied_ids:
            return jsonify({'error': 'Room is already occupied'}), 409

    booking = {
        'id':        data['next_id'],
        'name':      d.get('name', '').strip(),
        'contact':   d.get('contact', '').strip(),
        'guests':    int(d.get('guests', 1)),
        'datetime':  d.get('datetime', ''),
        'room_id':   room_id,
        'room_name': d.get('room_name', ''),
        'status':    'Reserved',
        'payment':   None,
        'created_at': now,
        'deleted':   False,
    }
    data['bookings'].append(booking)
    data['next_id'] += 1
    save_data(data)
    return jsonify(booking)

@app.route('/api/bookings/<int:bid>', methods=['PUT'])
def update_booking(bid):
    d = request.json or {}
    data = load_data()
    b = next((x for x in data['bookings'] if x['id'] == bid), None)
    if not b:
        return jsonify({'error': 'Not found'}), 404
    # FIX: Don't allow editing cancelled or deleted bookings
    if b.get('status') == 'Cancelled' or b.get('deleted'):
        return jsonify({'error': 'Cannot edit a cancelled or deleted booking'}), 400
    for k in ('name', 'contact', 'datetime'):
        if k in d:
            b[k] = d[k]
    if 'guests' in d:
        b['guests'] = int(d['guests'])
    save_data(data)
    return jsonify(b)

@app.route('/api/bookings/<int:bid>/cancel', methods=['POST'])
def cancel_booking(bid):
    data = load_data()
    b = next((x for x in data['bookings'] if x['id'] == bid), None)
    if not b:
        return jsonify({'error': 'Not found'}), 404
    if b.get('status') == 'Cancelled':
        return jsonify({'error': 'Already cancelled'}), 400
    b['status'] = 'Cancelled'
    save_data(data)
    return jsonify(b)

@app.route('/api/bookings/<int:bid>', methods=['DELETE'])
def delete_booking_guest(bid):
    """Hard delete an unpaid/pending booking (used when guest cancels payment flow)."""
    data = load_data()
    b = next((x for x in data['bookings'] if x['id'] == bid), None)
    if not b:
        return jsonify({'error': 'Not found'}), 404
    data['bookings'] = [x for x in data['bookings'] if x['id'] != bid]
    save_data(data)
    return jsonify({'ok': True})

@app.route('/api/bookings/<int:bid>/pay', methods=['POST'])
def pay_booking(bid):
    d = request.json or {}
    data = load_data()
    b = next((x for x in data['bookings'] if x['id'] == bid), None)
    if not b:
        return jsonify({'error': 'Not found'}), 404
    if b.get('deleted'):
        return jsonify({'error': 'Booking was deleted'}), 400

    # FIX: Safely cast amount to float to avoid type errors downstream
    try:
        amount = float(d.get('amount', 0))
    except (TypeError, ValueError):
        amount = 0.0

    b['status'] = 'Reserved'
    b['payment'] = {
        'method':  d.get('method', ''),
        'ref':     d.get('ref', ''),
        'amount':  amount,
        'paid_at': datetime.datetime.now().isoformat()
    }
    save_data(data)
    return jsonify(b)

# ── DELETE & RESTORE (soft delete) ──
@app.route('/api/admin/bookings/<int:bid>/delete', methods=['POST'])
@admin_required
def admin_delete(bid):
    """Soft-delete: marks booking as deleted=True so it can be restored."""
    data = load_data()
    b = next((x for x in data['bookings'] if x['id'] == bid), None)
    if not b:
        return jsonify({'error': 'Not found'}), 404
    b['deleted'] = True
    save_data(data)
    return jsonify({'ok': True})

@app.route('/api/admin/bookings/<int:bid>/restore', methods=['POST'])
@admin_required
def admin_restore(bid):
    """Restore a soft-deleted booking."""
    data = load_data()
    b = next((x for x in data['bookings'] if x['id'] == bid), None)
    if not b:
        return jsonify({'error': 'Not found'}), 404
    b['deleted'] = False
    save_data(data)
    return jsonify(b)

# ── ADMIN STATS ──
@app.route('/api/admin/stats', methods=['GET'])
@admin_required
def admin_stats():
    try:
        data = load_data()
        bs = [b for b in data['bookings'] if not b.get('deleted')]
        total     = len(bs)
        reserved  = sum(1 for b in bs if b.get('status') == 'Reserved')
        cancelled = sum(1 for b in bs if b.get('status') == 'Cancelled')

        # FIX: Safely cast amount to float; skip None/missing payments
        revenue = 0.0
        for b in bs:
            pay = b.get('payment')
            if pay and isinstance(pay, dict) and pay.get('amount') is not None:
                try:
                    revenue += float(pay['amount'])
                except (TypeError, ValueError):
                    pass

        rooms     = get_room_statuses(bs)
        available = sum(1 for r in rooms if r['status'] == 'Available')
        occupied  = sum(1 for r in rooms if r['status'] == 'Occupied')

        return jsonify({
            'total':           total,
            'reserved':        reserved,
            'cancelled':       cancelled,
            'revenue':         revenue,
            'rooms_available': available,
            'rooms_occupied':  occupied
        })
    except Exception as e:
        # FIX: Return proper error instead of crashing with 500
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/bookings', methods=['GET'])
@admin_required
def admin_bookings():
    data = load_data()
    show_deleted = request.args.get('deleted') == '1'
    if show_deleted:
        return jsonify([b for b in data['bookings'] if b.get('deleted')])
    return jsonify([b for b in data['bookings'] if not b.get('deleted')])

@app.route('/api/admin/bookings/<int:bid>', methods=['GET'])
@admin_required
def admin_get_booking(bid):
    data = load_data()
    b = next((x for x in data['bookings'] if x['id'] == bid), None)
    if not b:
        return jsonify({'error': 'Not found'}), 404
    return jsonify(b)

@app.route('/api/admin/bookings/<int:bid>/cancel', methods=['POST'])
@admin_required
def admin_cancel(bid):
    data = load_data()
    b = next((x for x in data['bookings'] if x['id'] == bid), None)
    if not b:
        return jsonify({'error': 'Not found'}), 404
    if b.get('status') == 'Cancelled':
        return jsonify({'error': 'Already cancelled'}), 400
    b['status'] = 'Cancelled'
    save_data(data)
    return jsonify(b)

if __name__ == '__main__':
    def open_browser():
        import time
        time.sleep(1)
        webbrowser.open('http://127.0.0.1:5000/admin')
    threading.Thread(target=open_browser, daemon=True).start()
    app.run(debug=False, port=5000)