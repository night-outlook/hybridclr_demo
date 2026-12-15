import sys
import unittest
from unittest.mock import patch

import resource_bee_probe as bee


class BeeTests(unittest.TestCase):
    @unittest.skipUnless(sys.platform == 'darwin', 'macOS fixture')
    def test_producer_consumer(self):
        on, off = bee.probe()
        for r in (on, off):
            nodes = r['actions']
            self.assertFalse(r['runtimeAcceptance'] or r['executionAuthorized'])
            for left, right, path in [('PCH', 'Object', 'prefix.pch'), ('Object', 'Link', 'fixture.o')]:
                self.assertEqual(nodes[left]['outputs'][path], nodes[right]['before'][path])
            for header in ('prefix.h', 'value.h'):
                self.assertEqual(nodes['PCH']['before'][header], nodes['Object']['before'][header])
            for node in nodes.values():
                self.assertEqual(node['before'][node['argv'][0]], bee.PINS[node['argv'][0]])
                self.assertEqual(node['before'], node['after'])
            self.assertEqual(nodes['Link']['before'][bee.SYSTEM], bee.PINS[bee.SYSTEM])
            self.assertGreater(r['allocated'], 0)
        self.assertEqual(on['dag'], off['dag'])
        self.assertNotEqual(on['inputIdentity'], off['inputIdentity'])

    def test_events(self):
        events = []
        for i, (label, name) in enumerate([('PCH', 'prefix.pch'), ('Object', 'fixture.o'),
                                           ('Link', 'fixture.dylib')]):
            events.append(dict(msg='runNodeAction', index=i, annotation=label))
            events.append(dict(msg='noderesult', index=i, annotation=label, exitcode=0, outputfile=name))
        bee.check_events(events)
        for changed in (events[:-1], events*2, events[::-1], events[:-1]+[dict(events[-1], exitcode=1)]):
            self.assertRaises(ValueError, bee.check_events, changed)

    def test_unknown_mode(self):
        self.assertRaises(ValueError, bee.graph, 'unknown')

    @unittest.skipUnless(sys.platform == 'darwin', 'macOS fixture')
    def test_tool_drift_before_run(self):
        with patch.object(bee, 'digest', return_value='0'*64), patch.object(bee, 'run') as run:
            with self.assertRaisesRegex(ValueError, 'tool or SDK drift'):
                bee.probe()
            run.assert_not_called()
