import requests
import os

BASE = 'http://127.0.0.1:8000'
A1 = os.path.join(os.path.dirname(__file__), 'test_audio', 'speaker_a_1.wav')
A2 = os.path.join(os.path.dirname(__file__), 'test_audio', 'speaker_a_2.wav')
B1 = os.path.join(os.path.dirname(__file__), 'test_audio', 'speaker_b_1.wav')

s = requests.Session()

print('Creating profiles...')
resp = s.post(f'{BASE}/profiles', files={'audio': open(A1,'rb')}, data={'user_id':'alice'})
print(resp.json())
resp = s.post(f'{BASE}/profiles', files={'audio': open(B1,'rb')}, data={'user_id':'bob'})
print(resp.json())

print('Identifying sample (should be alice)')
resp = s.post(f'{BASE}/identify', files={'audio': open(A2,'rb')})
print(resp.json())

print('All tests done')
