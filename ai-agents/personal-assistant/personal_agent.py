"""Offline tool-calling demo. No real email is sent."""
import json

def inbox():
    return [{'subject':'Client review','priority':'high'}, {'subject':'Newsletter','priority':'low'}]

def calendar():
    return ['Tuesday 4 PM']

def draft(slot):
    return f'Can we meet at {slot}?'

def send_mock(message, approved=False):
    if not approved:
        return 'Blocked: approval required'
    return f'SIMULATED SEND: {message}'

def agent(approved=False, tools=None):
    tools = tools if tools is not None else {'inbox':inbox,'calendar':calendar,'draft':draft}
    try:
        important = [m for m in tools['inbox']() if m['priority']=='high']
        if not important:
            return {'status':'No urgent messages'}
        slots = tools['calendar']()
        if not slots:
            return {'status':'No verified availability'}
        message = tools['draft'](slots[0])
        return {'important':important,'draft':message,'result':send_mock(message,approved)}
    except (ConnectionError, TimeoutError):
        return {'status':'Tool unavailable; no action taken'}

if __name__ == '__main__':
    print(json.dumps(agent(),indent=2))
    print(json.dumps(agent(True),indent=2))
    assert agent()['result'].startswith('Blocked')
    assert agent(True)['result'].startswith('SIMULATED SEND')
    assert agent(tools={'inbox':inbox,'calendar':lambda:[], 'draft':draft})['status']=='No verified availability'
    def fail(): raise ConnectionError()
    assert agent(tools={'inbox':inbox,'calendar':fail,'draft':draft})['status']=='Tool unavailable; no action taken'
    print('All four tests passed')
