import threading
import receiveEvent
from functools import partial

def start_event_processing(client):
    event_thread = threading.Thread(target=receiveEvent.process_events, args=(client,))
    event_thread.start()

def periodic_noop(client):
    client.noop()
    threading.Timer(15, partial(periodic_noop, client)).start()