from CHRLINE_Square import CHRLINE
from event_trace import start_event_processing
from event_trace import periodic_noop

client = CHRLINE()

start_event_processing(client)
periodic_noop(client)