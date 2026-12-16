import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / 'skills/codex-efficiency-plus/scripts'
sys.path.insert(0, str(SCRIPTS))
from trace_summary import summarize


class TraceSummaryTests(unittest.TestCase):
    def test_numeric_only_and_counts(self):
        rows = [
            {'type':'response_item','payload':{'type':'function_call','name':'spawn_agent','call_id':'1','arguments':'secret prompt'}},
            {'type':'response_item','payload':{'type':'function_call','name':'private_tool_name','call_id':'2','arguments':'secret path'}},
            {'type':'response_item','payload':{'type':'function_call_output','call_id':'1','output':'xyz'}},
            {'type':'response_item','payload':{'type':'function_call_output','call_id':'2','output':'é' * 10}},
            {'type':'response_item','payload':{'type':'custom_tool_call_output','call_id':'missing','output':'secret'}},
            {'type':'response_item','payload':{'type':'function_call_output','call_id':'2'}},
            {'type':'response_item','payload':{'type':'message','content':[{'type':'input_image','image_url':'secret image'}]}},
            {'type':'response_item','payload':{'type':[]}},
            {'type':'event_msg','payload':{'type':'token_count','info':{'total_token_usage':{'input_tokens':100,'cached_input_tokens':30,'output_tokens':40,'reasoning_output_tokens':25}}}},
        ]
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'secret.jsonl'
            p.write_text('\n'.join(json.dumps(r) for r in rows)+'\ninvalid\n', encoding='utf-8')
            r=summarize(p)
            self.assertEqual(r['observed_spawn_agent_calls'],1)
            self.assertEqual(r['tool_output_payload_utf8_bytes'],{'delegation':3,'other':20,'unmatched':6})
            self.assertEqual(r['largest_tool_output_payload_bytes'],20)
            self.assertEqual(r['outputs_without_payload'],1)
            self.assertEqual(r['message_image_items'],1)
            self.assertEqual(r['malformed_lines'],1)
            self.assertEqual(r['usage']['last_cumulative_token_counters']['reasoning_output_tokens'],25)
            self.assertNotIn('secret',json.dumps(r))
            self.assertNotIn('private_tool_name',json.dumps(r))
            out=subprocess.check_output([sys.executable,str(SCRIPTS/'trace_summary.py'),str(p),str(p)],text=True)
            self.assertEqual(len(json.loads(out)['rollouts']),2)
            self.assertNotIn('secret',out)
    def test_empty(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'empty.jsonl';p.touch()
            self.assertEqual(summarize(p)['largest_tool_output_payload_bytes'],0)
    def test_structured_payload(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x.jsonl';p.write_text(json.dumps({'type':'response_item','payload':{'type':'function_call_output','output':{'private':'value'}}}),encoding='utf-8')
            self.assertGreater(summarize(p)['tool_output_payload_utf8_bytes']['unmatched'],0)
            self.assertNotIn('private',json.dumps(summarize(p)))
