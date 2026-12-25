import os, subprocess, sys, tempfile, unittest
from PIL import Image, ImageDraw

SCRIPT = os.path.join(os.path.dirname(__file__), "..", "scripts", "before_after.py")
CIRCLE = (240, 68, 56)


class BeforeAfter(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.b, self.a, self.out = (os.path.join(self.tmp.name, n) for n in ("b.png", "a.png", "out.png"))
        im = Image.new("RGB", (800, 600), (20, 20, 30))
        im.save(self.b)
        ImageDraw.Draw(im).rectangle((300, 200, 399, 239), fill=(255, 255, 255))
        im.save(self.a)

    def run_it(self, *args):
        return subprocess.run([sys.executable, SCRIPT, *args], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)

    def reds(self, box):
        with Image.open(self.out) as im:
            return sum(1 for p in im.convert("RGB").crop(box).getdata() if p == CIRCLE)

    def test_find_names_the_changed_area(self):
        self.assertEqual(self.run_it("find", self.b, self.a).stdout.strip(), "300,200,100,40")

    def test_find_says_when_nothing_changed(self):
        self.assertIn("the same", self.run_it("find", self.b, self.b).stdout)

    def test_find_warns_about_different_sizes(self):
        Image.new("RGB", (700, 600)).save(self.a)
        self.assertIn("Sizes differ", self.run_it("find", self.b, self.a).stdout)

    def test_a_circle_goes_around_the_thing_on_both_halves(self):
        r = self.run_it("make", self.b, self.a, "--out", self.out, "--crop", "200,100,400,300", "--circle", "300,200,100,40", "--side")
        self.assertEqual(r.returncode, 0, r.stdout)
        with Image.open(self.out) as im:
            self.assertEqual(im.size, (870, 376))
        self.assertGreater(self.reds((0, 0, 435, 376)), 100)
        self.assertGreater(self.reds((435, 0, 870, 376)), 100)
        self.assertEqual(self.reds((450 + 105, 56 + 105, 450 + 195, 56 + 135)), 0)  # nothing drawn over the thing

    def test_a_removed_thing_is_circled_in_before_only(self):
        self.run_it("make", self.b, self.a, "--out", self.out, "--crop", "200,100,400,300", "--circle-before", "300,200,100,40", "--side")
        self.assertGreater(self.reds((0, 0, 435, 376)), 100)
        self.assertEqual(self.reds((435, 0, 870, 376)), 0)

    def test_zoom_and_stack(self):
        self.run_it("make", self.b, self.a, "--out", self.out, "--crop", "280,180,140,80", "--circle", "300,200,100,40", "--zoom", "3", "--stack")
        with Image.open(self.out) as im:
            self.assertEqual(im.size, (460, 632))

    def test_it_refuses_what_would_mislead(self):
        for args, words in ((["--crop", "0,0,100,100", "--circle", "300,200,100,40"], "outside the crop"),
                            (["--crop", "700,500,400,400", "--circle", "700,500,10,10"], "outside the picture"),
                            ([], "Nothing is circled"),
                            (["--circle", "1,2,3"], "x,y,w,h")):
            r = self.run_it("make", self.b, self.a, "--out", self.out, *args)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn(words, r.stdout)
            self.assertFalse(os.path.exists(self.out))

    def test_a_missing_picture_is_named(self):
        self.assertIn("No such picture", self.run_it("find", "nope.png", self.a).stdout)


if __name__ == "__main__":
    unittest.main()
