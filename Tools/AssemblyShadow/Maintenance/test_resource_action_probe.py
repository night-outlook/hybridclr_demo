from dataclasses import replace
import json
import sys
import unittest
import zlib

import resource_action_probe as action


@unittest.skipUnless(sys.platform == 'darwin', 'macOS compiler fixture')
class ActionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items, cls.pins = action.probe()

    def test_round_trip_after_overwrite(self):
        a, b = (action.restore(self.items[m], m, self.pins[m]) for m in action.MODES)
        self.assertNotEqual(a, b)
        for item in self.items.values():
            record = json.loads(item.manifest)
            self.assertEqual(record['build']['before'], record['scan']['before'])
            self.assertEqual(record['build']['after']['fixture.d'],
                             record['scan']['after']['fixture.d'])
            for step in ('scan', 'build'):
                self.assertEqual(record[step]['process']['exit'], 0)

    def test_swapped_package(self):
        with self.assertRaisesRegex(ValueError, 'wrong package'):
            action.restore(self.items['on'], 'off', self.pins['on'])

    def test_modified_record(self):
        item = self.items['on']
        for altered in (replace(item, manifest=item.manifest+b' '),
                        replace(item, payload=self.items['off'].payload)):
            with self.assertRaisesRegex(ValueError, 'capture changed'):
                action.restore(altered, 'on', self.pins['on'])

    def test_invalid_streams(self):
        item = self.items['on']
        for payload in (item.payload[:-1], item.payload+b'junk', self.items['off'].payload,
                        zlib.compress(b'x'*(action.host.LIMIT+1))):
            altered = replace(item, payload=payload)
            with self.assertRaisesRegex(ValueError, 'invalid packed'):
                action.restore(altered, 'on', altered.digest())
