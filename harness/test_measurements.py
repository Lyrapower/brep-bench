"""Independent malformed-result controls for the ordinary STL and STEP graders."""
import math
import unittest
import run
import stl


class Measurements(unittest.TestCase):
    def setUp(self):
        a, b, c, d = (0.,0.,0.), (1.,0.,0.), (0.,1.,0.), (0.,0.,1.)
        self.tri = [(a,c,b), (a,b,d), (b,c,d), (a,d,c)]
        self.mesh = stl.check(self.tri)
        self.case = {"expect": {
            "area": {"value": (3 + math.sqrt(3))/2}, "volume": {"value": 1/6},
            "centroid": {"value": [0.25]*3},
            "inertia": {"value": [[1/80 if i==j else 1/480 for i in range(3)] for j in range(3)]}}}

    def test_reference_mesh(self):
        self.assertEqual(run.grade(self.case, {"status":"ok", "measured":"mesh"}, self.mesh)[0], "pass")
        self.assertEqual(run.grade_step(self.case, self.mesh)[0], "pass")
        self.assertFalse(stl.check(self.tri[:-1])["closed"])

    def test_invalid_measures_rejected(self):
        for bad in ({"area": float("nan")}, {"volume": True}, {"inertia": [[1/80]]},
                    {"centroid": [0.25,0.25]}, {"inertia": [[float("nan")]*3]*3}):
            with self.subTest(bad=bad):
                reply = dict(self.mesh, **bad, status="ok")
                self.assertEqual(run.grade(self.case,reply,self.mesh)[0], "wrong")
                self.assertEqual(run.grade_step(self.case,reply)[0], "wrong")

    def test_unsettled_still_requires_solid(self):
        for triangles in ([((0.,0.,0.),)*3], [tuple(reversed(f)) for f in self.tri]):
            mesh = stl.check(triangles)
            self.assertEqual(run.grade({"expect":None}, {"status":"ok"}, mesh)[0],"wrong")
        self.assertEqual(run.grade_step({"expect":None}, {"volume":float("nan")})[0],"wrong")

    def test_short_ascii_vertex_and_nonfinite_coordinates(self):
        for bad in ((0.,0.), (float("inf"),0.,0.)):
            with self.assertRaises(ValueError):
                stl.check([(bad,*self.tri[0][1:])])


if __name__ == "__main__":
    unittest.main()
