import unittest
import numpy as np
from .nq_c04_projection import project, legs_from_prefix, clusters, choose, decide


def bars(prices):
    return np.array([[i*300, 1, p, p+1, p-1, p, 1, (i+1)*300] for i,p in enumerate(prices)], float)


class C04Tests(unittest.TestCase):
    def test_formula(self):
        self.assertEqual(project(100,110),145); self.assertEqual(project(110,100),65)

    def test_confirmation_future_poison(self):
        a=bars([105,104,100,104,105,108,110,108,105,104,100,103,104])
        self.assertEqual(legs_from_prefix(a[:8],2400),[])
        first=legs_from_prefix(a,2700)
        self.assertEqual(len(first),1); self.assertEqual(first[0]['available_at'],2700)
        b=a.copy(); b[9:,2:7]=1e9
        self.assertEqual(first,legs_from_prefix(b,2700))
        self.assertEqual(first[0],legs_from_prefix(a,3900)[0])
        late=a[:9].copy(); late[-1,7]=99999
        self.assertEqual(legs_from_prefix(late,2700),[])

    def test_ties_double_pivot_gaps_contract(self):
        self.assertEqual(legs_from_prefix(bars([100]*8),2400),[])
        a=bars([105,104,100,104,105,108,110,108,105])
        a[2,3]=120
        self.assertEqual(legs_from_prefix(a,2700),[])
        a=bars([105,104,100,104,105,108,110,108,105,104])
        a[5,2]=np.nan
        self.assertEqual(legs_from_prefix(a,3000),[])
        a=bars([105,104,100,104,105,108,110,108,105]); a[5:,1]=2
        self.assertEqual(legs_from_prefix(a,2700),[])

    def test_clusters_exhaustive_small(self):
        from itertools import combinations
        for values in [[100,120,140],[100,100,100],[100,141,180],[100,139.75,140]]:
            legs=[dict(id=str(i),available_at=i) for i in range(3)]
            actual=clusters(values,legs)
            valid=[set(s) for n in [2,3] for s in combinations(range(3),n) if max(values[i] for i in s)-min(values[i] for i in s)<=40]
            expected=[s for s in valid if not any(s<t for t in valid)]
            self.assertEqual({tuple(sorted(r['ids'])) for r in actual},{tuple(str(i) for i in sorted(s)) for s in expected})
            for r in actual:
                self.assertEqual(r['center']*4,round(r['center']*4)); self.assertLessEqual(r['span'],40)

    def test_tie_fallback_common_invalid(self):
        cat=[dict(center=v,count=2,span=10,oldest_confirmation=1,ids=['a','b']) for v in [150,140,60]]
        self.assertEqual(choose(cat,[130,70],[160,50])[0],[140,60])
        self.assertEqual(decide([],None,[130,70],[160,50],2)['projection']['levels'],[160,50])
        legs=[dict(id=str(i),available_at=i,value=10) for i in range(2)]
        r=decide(legs,100,[130,70],[160,50],1)
        self.assertEqual(r['projection']['reason'],'invalid_scale_or_catalogue_common')
        self.assertEqual(r['projection']['levels'],r['placebo']['levels'])

    def test_nonfinite_common_fallback_before_rounding(self):
        for value,scale in [(float('nan'),100),(float('inf'),100),(1.7e308,1.7e308)]:
            legs=[dict(id=str(i),available_at=i,value=value) for i in range(2)]
            r=decide(legs,scale,[130,70],[160,50],2)
            for m in r:
                self.assertEqual(r[m]['reason'],'invalid_scale_or_catalogue_common')
                self.assertEqual(r[m]['levels'],[160,50])


if __name__=='__main__':unittest.main()
