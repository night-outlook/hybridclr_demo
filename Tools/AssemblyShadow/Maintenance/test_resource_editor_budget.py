from dataclasses import replace
from unittest import TestCase
from unittest.mock import patch

import resource_editor_budget as budget
from resource_capacity import RAW, Snapshot, GIB


class DualCacheTests(TestCase):
    def setUp(self):
        self.sizes = 707092480,1409363968,1183211520
        self.sample = Snapshot('a'*64,1,{'old':RAW,budget.TASK:budget.RETAINED},
                               RAW+budget.RETAINED,75*GIB,0)
        p = patch.object(budget,'ROSTER',budget.sha(budget.json.dumps(
            {'old':RAW},separators=(',',':')).encode()))
        p.start()
        self.addCleanup(p.stop)

    def test_budget(self):
        result = budget.estimate(self.sample,self.sizes)
        self.assertEqual(result['generationDeficit'],2640494592)
        self.assertEqual(result['concurrentCacheBytes'],3910639616)
        self.assertEqual(result['stressMargin6GiB'],-186175488)
        self.assertLess(result['registryTreeStageMargin'],0)
        self.assertFalse(result['executionAuthorized'])

    def test_drift(self):
        for rows in ({'old':RAW},{'old':RAW-1,budget.TASK:budget.RETAINED+1},
                     {'new':RAW,budget.TASK:budget.RETAINED}):
            self.assertRaises(ValueError,budget.estimate,replace(self.sample,rows=rows),self.sizes)
        self.assertRaises(ValueError,budget.estimate,self.sample,(0,*self.sizes[1:]))
