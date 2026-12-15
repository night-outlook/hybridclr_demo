import unittest

from resource_editor_replay import check_order


class EditorTests(unittest.TestCase):
    def setUp(self):
        self.nodes = {i: {'Outputs': [str(i)]} for i in (2, 3, 4, 102)}
        self.log = []
        for i in (3, 2, 4, 102):
            self.log.append(dict(msg='runNodeAction', index=i))
            self.log.append(dict(msg='noderesult', index=i, outputfile=str(i)))

    def test_independent_response_order(self):
        check_order(self.log, self.nodes)
        check_order(self.log[2:4]+self.log[:2]+self.log[4:], self.nodes)

    def test_compile_before_response(self):
        self.log[3], self.log[4] = self.log[4], self.log[3]
        self.assertRaisesRegex(ValueError, 'producer order', check_order, self.log, self.nodes)

    def test_copy_before_compile(self):
        self.log[5], self.log[6] = self.log[6], self.log[5]
        self.assertRaisesRegex(ValueError, 'producer order', check_order, self.log, self.nodes)

    def test_wrong_response_path(self):
        self.log[1]['outputfile'] = 'other'
        self.assertRaisesRegex(ValueError, 'event output', check_order, self.log, self.nodes)

    def test_duplicate(self):
        self.assertRaisesRegex(ValueError, 'duplicate', check_order, self.log+self.log, self.nodes)
