import unittest
from shotcheck import validate
class ShotCheckTests(unittest.TestCase):
    def plan(self, shots):
        return {"fps":24, "total_frames":48, "shots":shots}
    def shot(self, name,start,end):
        return {"id":name,"start_frame":start,"end_frame":end}
    def test_complete(self):
        self.assertTrue(validate(self.plan([self.shot("b",24,48),self.shot("a",0,24)]))["passed"])
    def test_gap(self):
        result=validate(self.plan([self.shot("a",2,24),self.shot("b",30,48)]))
        self.assertEqual([(x["start_frame"],x["end_frame"]) for x in result["issues"]],[(0,2),(24,30)])
    def test_overlap(self):
        result=validate(self.plan([self.shot("a",0,30),self.shot("b",10,20),self.shot("c",30,48)]))
        self.assertEqual(result["issues"][0]["kind"],"overlap")
        self.assertEqual(result["issues"][0]["end_frame"],20)
    def test_duplicate_and_bad_range(self):
        result=validate(self.plan([self.shot("a",0,20),self.shot("a",20,48),self.shot("x",48,49)]))
        self.assertEqual({x["kind"] for x in result["issues"]},{"duplicate_id","invalid_range"})
    def test_bool_rejected(self):
        with self.assertRaises(ValueError): validate({"fps":True,"total_frames":1,"shots":[]})
    def test_empty(self):
        self.assertEqual(validate(self.plan([]))["issues"][0]["end_frame"],48)
    def test_no_mutation(self):
        import copy
        plan=self.plan([self.shot("a",1,24)])
        old=copy.deepcopy(plan)
        validate(plan)
        self.assertEqual(plan,old)
if __name__ == "__main__": unittest.main()
