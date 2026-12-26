import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

try:
    import cv2
    import numpy as np
except ImportError:
    cv2 = None

CLI = Path(__file__).resolve().parents[1] / 'skills/video-analysis/scripts/video.py'


@unittest.skipUnless(cv2 and shutil.which('ffprobe') and shutil.which('ffmpeg'), '需要视频分析工具链')
class VideoTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.src = self.root / '平移 样本.avi'
        self.pic = self.root / '局部.png'
        rng = np.random.default_rng(12)
        base = rng.integers(0, 140, (180, 320), dtype=np.uint8)
        writer = cv2.VideoWriter(str(self.src), cv2.VideoWriter_fourcc(*'FFV1'), 25, (320, 180), False)
        self.assertTrue(writer.isOpened())
        for i in range(50):
            f = np.roll(base, min(i, 8) if i < 12 else i, 1)
            if i in (18, 19):
                f[40:80, 80:120] += 110
            if i == 18:
                cv2.imencode('.png', f[25:95, 60:135])[1].tofile(self.pic)
            writer.write(255 - f if i >= 32 else f)
        writer.release()

    def call(self, *args, fail=False):
        out = self.root / 'out'
        cmd = [sys.executable, str(CLI), str(self.src), '--out', str(out), *map(str, args)]
        p = subprocess.run(cmd, capture_output=True, timeout=45)
        if fail:
            self.assertNotEqual(p.returncode, 0)
            self.assertNotIn(b'Traceback', p.stderr)
            return
        self.assertEqual(p.returncode, 0, p.stderr)
        return json.loads((out / 'report.json').read_text(encoding='utf8'))

    def test_events(self):
        r = self.call()
        self.assertEqual(r['frames'], 50)
        self.assertEqual(r['cuts'], [32])
        self.assertEqual(r['repeats'], [[9, 11]])
        self.assertEqual(len(r['flashes']), 1)
        a, b, x, y, w, h = r['flashes'][0]
        self.assertLessEqual(max(abs(a-18), abs(b-19)), 1)
        self.assertTrue(x < 120 and x+w > 80 and y < 80 and y+h > 40)
        self.assertEqual(self.call(), r)

    def test_track_and_compare(self):
        r = self.call('--image', self.pic, '--peer', self.src)
        self.assertIn(r['match']['frame'], [18, 19])
        self.assertGreater(len(r['track']), 3)
        self.assertEqual(r['track'], r['peer_track'])
        self.assertTrue((self.root/'out'/r['evidence']).exists())

    def test_missing_match(self):
        noise = np.random.default_rng(18).integers(0, 255, (60, 80), dtype=np.uint8)
        cv2.imencode('.png', noise)[1].tofile(self.pic)
        self.assertIsNone(self.call('--image', self.pic)['match'])

    def test_variable_pts(self):
        dest = self.root / 'variable.mkv'
        subprocess.run(['ffmpeg', '-v', 'error', '-i', str(self.src), '-vf',
                        'setpts=PTS+gte(N\\,20)*5', '-fps_mode', 'vfr', '-c:v', 'ffv1', str(dest)], check=True)
        self.src = dest
        r = self.call()
        self.assertAlmostEqual(r['pts'][20]-r['pts'][19], .24, places=3)
        self.assertEqual(r['gaps'], [20])

    def test_output_is_private_and_no_overwrite(self):
        report = self.call('--image', self.pic)
        self.assertNotIn(str(self.root), json.dumps(report, ensure_ascii=False))
        self.assertNotIn(self.src.name, json.dumps(report, ensure_ascii=False))
        self.call(fail=True)
        self.assertEqual(report, self.call('--image', self.pic))

    def test_flat_image(self):
        cv2.imencode('.png', np.zeros((100, 100), np.uint8))[1].tofile(self.pic)
        self.call('--image', self.pic, fail=True)
        self.assertEqual(len(list(self.root.iterdir())), 2)

    def test_nearby_flashes_are_grouped(self):
        dest = self.root / 'group.mkv'
        subprocess.run(['ffmpeg', '-v', 'error', '-i', str(self.src), '-vf',
                        'drawbox=x=80:y=40:w=40:h=40:c=white:t=fill:enable=eq(n\\,21)',
                        '-c:v', 'ffv1', str(dest)], check=True)
        self.src = dest
        r = self.call()
        self.assertEqual([b[:2] for b in r['flashes']], [[18, 21]])

    def test_global_flash_not_two_cuts(self):
        dest = self.root / 'flash.mkv'
        subprocess.run(['ffmpeg', '-v', 'error', '-i', str(self.src), '-vf',
                        'negate=enable=eq(n\\,25)', '-c:v', 'ffv1', str(dest)], check=True)
        self.src = dest
        r = self.call()
        self.assertEqual(r['cuts'], [32])
        self.assertEqual(r['global_flashes'], [[25, 25]])

    def test_missing_tools(self):
        p = subprocess.run([sys.executable, '-S', str(CLI), str(self.src), '--out', str(self.root/'out')],
                           capture_output=True, timeout=10)
        self.assertNotEqual(p.returncode, 0)
        self.assertNotIn(b'Traceback', p.stderr)
        self.assertFalse((self.root/'out').exists())

    def test_invalid_peer(self):
        self.call('--peer', self.src, fail=True)
        self.call('--image', self.pic, '--peer', self.src, '--offset', 300, fail=True)

    def test_ambiguous(self):
        doubled = self.root / 'double.avi'
        subprocess.run(['ffmpeg', '-v', 'error', '-stream_loop', '1', '-i', str(self.src),
                        '-c', 'copy', str(doubled)], check=True)
        self.src = doubled
        r = self.call('--image', self.pic)
        self.assertTrue(r['match']['ambiguous'])
        self.assertNotIn('track', r)

    def test_corrupt(self):
        self.src.write_bytes(b'invalid')
        self.call(fail=True)
