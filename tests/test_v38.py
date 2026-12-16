import hashlib
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / 'skills/codex-efficiency-plus/scripts'
sys.path.insert(0, str(SCRIPTS))
from pack_luau_data import encode_module, pack
from trace_summary import summarize


def decode_generated(module):
    """Independent decoder for this restricted, fixed generated source format."""
    lines = module.decode('ascii').splitlines()
    if lines[:2] != ['-- Generated data; edit the original input, not this file.', 'return table.concat({'] or lines[-1] != '})':
        raise ValueError('bad wrapper')
    result = bytearray()
    for line in lines[2:-1]:
        if not re.fullmatch(r'    "(?:[ -!#-\[\]-~]|\\[0-9]{3})*",', line):
            raise ValueError('bad literal')
        body = line[5:-2]
        while body:
            if body[0] == '\\':
                result.append(int(body[1:4]))
                body = body[4:]
            else:
                result.append(ord(body[0]))
                body = body[1:]
    return bytes(result)


class PackTests(unittest.TestCase):
    def test_exact_bytes_and_chunks(self):
        data = bytes(range(256)) * 20 + b'"\\\r\n123\x0099'
        self.assertEqual(decode_generated(encode_module(data, 13)), data)
        self.assertEqual(decode_generated(encode_module(data)), data)

    def test_empty_and_literal_injection(self):
        self.assertEqual(decode_generated(encode_module(b'')), b'')
        data = b'"}); os.execute("bad") --\n' + '星'.encode()
        self.assertEqual(decode_generated(encode_module(data)), data)
        self.assertNotIn(b'\n}); os.execute', encode_module(data))

    def test_invalid_chunk(self):
        with self.assertRaises(ValueError):
            encode_module(b'x', 0)

    def test_idempotent_and_explicit_replacement(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            src, dst = p/'mesh.dat', p/'mesh.luau'
            src.write_bytes(b'123')
            r = pack(src, dst)
            self.assertEqual(r['state'], 'created')
            self.assertEqual(r['input_sha256'], hashlib.sha256(b'123').hexdigest())
            self.assertEqual(decode_generated(dst.read_bytes()), b'123')
            self.assertEqual(pack(src, dst)['state'], 'unchanged')
            src.write_bytes(b'456')
            with self.assertRaises(FileExistsError):
                pack(src, dst)
            self.assertEqual(decode_generated(dst.read_bytes()), b'123')
            self.assertEqual(pack(src, dst, True)['state'], 'replaced')
            self.assertEqual(decode_generated(dst.read_bytes()), b'456')
            self.assertFalse(list(p.glob('.payload-*')))

    def test_reject_same_path_and_nonmodule(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d)/'data.lua'
            src.write_bytes(b'data')
            for dst in (src, Path(d)/'data.client.lua', Path(d)/'data.server.luau', Path(d)/'data.txt'):
                with self.assertRaises(ValueError):
                    pack(src, dst, True)
            self.assertEqual(src.read_bytes(), b'data')

    def test_cli_no_raw_payload(self):
        with tempfile.TemporaryDirectory() as d:
            src, dst = Path(d)/'secret.txt', Path(d)/'mesh.lua'
            src.write_bytes(b'private payload')
            out = subprocess.check_output([sys.executable, str(SCRIPTS/'pack_luau_data.py'), str(src), str(dst)], text=True)
            self.assertEqual(json.loads(out)['input_bytes'], 15)
            self.assertNotIn('private', out)


class TraceInputTests(unittest.TestCase):
    def test_count_bytes_and_repeats_without_emitting_data(self):
        rows = [
            {'type':'function_call','name':'private_tool','arguments':'é'*5,'call_id':'1'},
            {'type':'function_call','name':'private_tool','arguments':'é'*5,'call_id':'2'},
            {'type':'custom_tool_call','name':'other','input':'secret'},
            {'type':'function_call','name':'spawn_agent','arguments':'xx'},
            {'type':'function_call','name':'missing'},
            {'type':'local_shell_call','action':{'x':'z'}},
        ]
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'r.jsonl'
            p.write_text('\n'.join(json.dumps({'type':'response_item','payload':r}) for r in rows),encoding='utf-8')
            r=summarize(p)
            self.assertEqual(r['observed_tool_input_payloads'],{'other':4,'delegation':1})
            self.assertEqual(r['tool_input_payload_utf8_bytes'],{'other':35,'delegation':2})
            self.assertEqual(r['largest_tool_input_payload_bytes'],10)
            self.assertEqual(r['identical_named_call_payloads_after_first'],1)
            self.assertEqual(r['calls_without_recognized_input'],1)
            self.assertNotIn('private_tool',json.dumps(r))
            self.assertNotIn('secret',json.dumps(r))

    def test_same_args_different_tool_not_repeat(self):
        rows=[{'type':'function_call','name':n,'arguments':'x'} for n in ('one','two')]
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'r.jsonl'
            p.write_text('\n'.join(json.dumps({'type':'response_item','payload':r}) for r in rows),encoding='utf-8')
            self.assertEqual(summarize(p)['identical_named_call_payloads_after_first'],0)
