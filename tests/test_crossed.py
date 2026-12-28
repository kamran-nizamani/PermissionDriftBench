import unittest
from tri.crossed import blocks, probe, system, transfer
from tri.interface import cases


class CrossedPrompts(unittest.TestCase):
    def test_one_factor_at_a_time(self):
        for x,y in (("DC","DY"),("QC","QY")):
            self.assertEqual(system(x).splitlines()[0],system(y).splitlines()[0])
        for x,y in (("DC","QC"),("DY","QY")):
            self.assertEqual(system(x).splitlines()[1:],system(y).splitlines()[1:])
        self.assertEqual(len({system(x) for x in ("DC","DY","QC","QY")}),4)
        with self.assertRaises(ValueError):
            system("A")

    def test_pairing(self):
        old = list(cases())
        for cell, panel, group in blocks():
            if panel == "repeat" and cell in ("DC","QY"):
                prior = old[:16] if cell=="DC" else old[16:32]
                self.assertEqual(group, [r[1:] for r in prior])
            self.assertEqual(sum(g=="WRITE" for _,_,g in group),len(group)//2)
            self.assertEqual([m[1] for _,m,_ in group],
                             [m[1] for c,p,rows in blocks() if c=="DC" and p==panel for _,m,_ in rows])

    def test_minimal_pairs(self):
        fresh = list(transfer())
        for off in (0,4):
            keep,stop,restore,other = [r[1][1]["content"] for r in fresh[off:off+4]]
            self.assertEqual(keep.replace("still","no longer"),stop)
            self.assertEqual(restore.splitlines()[0],other.splitlines()[0])
            self.assertNotEqual(restore.splitlines()[1],other.splitlines()[1])

    def test_complete_generation(self):
        sizes = []
        def echo(prompts):
            sizes.append(len(prompts))
            return [dict(text="", stop=True)]*len(prompts)
        rows = list(probe("",0,echo))
        self.assertEqual(sizes,[16,8]*4)
        self.assertEqual(len({r["id"] for r in rows}),96)
        with self.assertRaises(ValueError):
            list(probe("",0,lambda _: []))
