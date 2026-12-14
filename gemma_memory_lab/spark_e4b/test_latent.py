"""Algebraic tests for the offline estimators. No model outputs required."""
import unittest
import numpy as np
from latent_score import targets,ridge,geometry,patch_stats,normalize


class Internal(unittest.TestCase):
    def test_counterfactual_groups(self):
        for key,n in (("operation",320),("polarity",512)):
            s,t,y=targets(key).T
            self.assertEqual(len(y),n)
            idx=np.arange(n)
            np.testing.assert_array_equal(s^t,y)
            np.testing.assert_array_equal(y[idx^2],1-y)
            np.testing.assert_array_equal(s[idx^1],s)
            np.testing.assert_array_equal(y[idx^4],1-y)
            np.testing.assert_array_equal(t[idx^4],t)

    def test_transport_identity(self):
        # Differential learned from the other action transfers for an additive code,
        # flips sign when the sole representation is already the XOR output.
        h=targets("polarity")[:4].astype(float)
        contrast=h[[3,2,1,0]]-h[[1,0,3,2]]
        matched=h[[2,3,0,1]]-h
        np.testing.assert_array_equal(contrast[:,:2],matched[:,:2])
        np.testing.assert_array_equal(contrast[:,2],-matched[:,2])

    def test_training_only(self):
        rng=np.random.default_rng(342)
        x=rng.normal(size=(20,31))
        z=rng.normal(size=(15,31))
        y=np.arange(20)%2
        for mode in (False,True):
            p=ridge(x,y,z,mode)
            self.assertTrue(np.all((0<=p)&(p<=1)))
            np.testing.assert_allclose(p[:3],ridge(x,y,z[:3],mode))
            np.testing.assert_allclose(1-p,ridge(x,1-y,z,mode))

    def test_trajectory(self):
        rng=np.random.default_rng(870)
        x=normalize(rng.normal(size=(20,9,51)))
        self.assertTrue(np.all(geometry(x)[:,0]>=geometry(x)[:,1]))
        np.testing.assert_allclose(geometry(x),geometry(x[:,:,::-1]))
        self.assertTrue(np.isfinite(geometry(x*0)).all())

    def test_sham_comparison(self):
        y=targets("polarity")[:,2]
        m=y*2-1
        idx=np.arange(len(y))[(np.arange(len(y))//16)%2==0]
        values=np.stack([m]+[-m,-m,m]*3,1)
        out=patch_stats(dict(index=idx,margin=values[idx]),y,m)
        self.assertEqual(out["baseline_correct"],256)
        for v in out["effects"].values():
            self.assertEqual(v["transported_vs_rotated"]["fixes"],256)
            self.assertEqual(v["matched"]["correct_flip"],256)
            self.assertEqual(v["rotated"]["counterfactual_correct"],0)


if __name__=="__main__":
    unittest.main()
