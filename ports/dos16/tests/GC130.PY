# 1.30 preview: native GC scan table, retained pointers and upstream fixes.
import gc
import json
import array

gc.collect()
total = gc.mem_free() + gc.mem_alloc()
assert total >= 22000
assert total <= 60000

class Holder:
    def __init__(self, value):
        self.value = value

keepers = [Holder([i, str(i)]) for i in range(20)]
for cycle in range(12):
    raw = bytearray(1024)
    raw[0] = cycle
    raw[1023] = 91
    # Place another allocation in the heap before extending the raw buffer.
    blocker = [Holder(cycle)]
    raw.extend(b'x' * 512)
    data = array.array('H', [cycle, 65535, 1234])
    text = 'abc' * 300
    encoded = json.dumps({'text': text, 'value': cycle})
    gc.collect()
    assert raw[0] == cycle and raw[1023] == 91 and raw[-1] == 120
    assert list(data) == [cycle, 65535, 1234]
    assert blocker[0].value == cycle
    assert json.loads(encoded)['text'] == text
    for i in range(20):
        assert keepers[i].value == [i, str(i)]

assert not 'a'.startswith('long')
assert not 'a'.endswith('long')
try:
    int(None, 1)
except ValueError:
    pass
else:
    raise AssertionError('invalid int base must be validated first')
assert int(-5e-324) == 0
assert int(134217728.0) == 134217728
print('PASS preview_gc_core')
