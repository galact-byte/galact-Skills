"""本地视频巡检。帧索引从零开始，时间以第一张展示帧为原点。"""
import argparse
import hashlib
import json
import signal
import subprocess
import sys
import tempfile
from collections import deque
from pathlib import Path


def probe(path):
    raw = subprocess.check_output([
        'ffprobe', '-v', 'error', '-threads', '4', '-protocol_whitelist', 'file', '-select_streams', 'v:0',
        '-show_entries', 'stream=width,height,avg_frame_rate,nb_frames:frame=best_effort_timestamp_time',
        '-of', 'json', str(path)])
    data = json.loads(raw)
    stream = data['streams'][0]
    pts = [float(f['best_effort_timestamp_time']) for f in data['frames']]
    if not pts or int(stream.get('nb_frames', len(pts))) != len(pts):
        raise ValueError('展示帧数异常，检查截断或时间戳')
    if any(a >= b for a, b in zip(pts, pts[1:])):
        raise ValueError('展示时间戳非递增，不能可靠定位')
    return stream, [round(t-pts[0], 6) for t in pts]


def frames(path, w, h):
    cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-protocol_whitelist', 'file',
           '-threads', '4', '-noautorotate', '-i', str(path), '-map', '0:v:0', '-an',
           '-vf', f'scale={w}:{h}:flags=area,format=gray', '-fps_mode', 'passthrough',
           '-f', 'rawvideo', 'pipe:1']
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        try:
            while buf := proc.stdout.read(w*h):
                yield np.frombuffer(buf, np.uint8).reshape(h, w)
            if proc.wait():
                raise ValueError('视频解码失败')
        finally:
            if proc.poll() is None:
                proc.kill()


def templates(pic, ratio, w, h):
    if pic is None:
        return []
    if pic.std() < 2:
        raise ValueError('截图缺少纹理')
    options = []
    for scale in (.5, .75, 1., 1.2, 1.5, 2.):
        tw, th = [round(d*scale*ratio) for d in pic.shape[::-1]]
        if 8 <= tw <= w and 8 <= th <= h:
            options.append(cv2.resize(pic, (tw, th), interpolation=cv2.INTER_AREA))
    if not options:
        raise ValueError('截图尺寸不适用')
    return options


def locate(img, options):
    best = (-1, 0, 0, 0, 0)
    for tpl in options:
        _, score, _, (x, y) = cv2.minMaxLoc(cv2.matchTemplate(img, tpl, cv2.TM_CCOEFF_NORMED))
        best = max(best, (score, x, y, *tpl.shape[::-1]))
    return best


def group_flashes(events, cuts):
    groups = []
    boundaries = set(cuts)
    for start, end, x, y, w, h in events:
        if groups:
            a, b, u, v, width, height = groups[-1]
            nearby = start <= b+2 and boundaries.isdisjoint(range(b+1, start+1))
            if nearby and max(x, u) < min(x+w, u+width) and max(y, v) < min(y+h, v+height):
                left, top = min(x, u), min(y, v)
                groups[-1] = [a, end, left, top, max(x+w, u+width)-left, max(y+h, v+height)-top]
                continue
        groups.append([start, end, x, y, w, h])
    return groups


def scan(path, info, pts, pic):
    width, height = info['width'], info['height']
    w = min(320, width)
    ratio = w/width
    h = round(height*ratio)
    options = templates(pic, ratio, w, h)
    cuts, repeats, flashes, hits, metrics = [], [], [], [], []
    recent = deque(maxlen=5)
    prev = None
    global_flashes = []
    for i, img in enumerate(frames(path, w, h)):
        if options and i % (1 if len(pts) < 600 else 5) == 0:
            hits.append((*locate(img, options), i))
        blocks = cv2.resize(img, (24, 14), interpolation=cv2.INTER_AREA).astype('float32')
        change = 0.
        if prev is not None:
            diff = cv2.absdiff(prev, img)
            change = float(diff.mean())
            delta = blocks-last_blocks
            if change == 0:
                if repeats and repeats[-1][1] == i-1:
                    repeats[-1][1] = i
                else:
                    repeats.append([i, i])
            if change > 35 and (abs(delta) > 22).mean() > .55:
                # 突然变亮又迅速回到近似原画面，优先标为全局闪光候选。
                if cuts and i-cuts[-1] <= 3 and abs(blocks-before_cut).mean() < 10:
                    global_flashes.append([cuts.pop(), i-1])
                else:
                    before_cut = last_blocks
                    cuts.append(i)
                recent.clear()
            else:
                # 短暂局部亮度跳变必须在同一区域反向恢复。
                for start, onset in recent:
                    mask = (onset*delta < -45**2) & (abs(onset+delta) < 18)
                    if 2 <= mask.sum() <= 60:
                        x, y, bw, bh = cv2.boundingRect(mask.astype('uint8'))
                        flashes.append([start, i-1, x*width//24, y*height//14,
                                        round(bw*width/24), round(bh*height/14)])
                        recent.clear()
                        break
                if (abs(delta) > 45).sum() >= 2:
                    recent.append((i, delta))
                while recent and i-recent[0][0] >= 5:
                    recent.popleft()
        metrics.append((img.mean(), img.std(), cv2.Laplacian(img, cv2.CV_32F).var(), change))
        prev, last_blocks = img, blocks
    if len(metrics) != len(pts):
        raise ValueError('解码与展示时间轴帧数不一致')
    median = dict(zip(('luma', 'contrast', 'laplacian', 'frame_difference'),
                      np.median(metrics, axis=0).round(4).tolist()))
    intervals = np.diff(pts)
    gaps = (np.flatnonzero(intervals > 1.8*np.median(intervals))+1).tolist() if len(intervals) else []
    return dict(frames=len(pts), stream=info, pts=pts, gaps=gaps, cuts=cuts,
                global_flashes=global_flashes, repeats=repeats,
                flashes=group_flashes(flashes, cuts), median=median, scan_size=[w, h]), sorted(hits, reverse=True)


def window(path, lo, hi):
    cap = cv2.VideoCapture(str(path))
    try:
        cap.set(cv2.CAP_PROP_ORIENTATION_AUTO, 0)
        if lo and not cap.set(cv2.CAP_PROP_POS_FRAMES, lo):
            raise ValueError('无法跳转至目标帧')
        for i in range(lo, hi):
            ok, img = cap.read()
            if not ok:
                raise ValueError(f'无法复查第 {i} 帧')
            yield i, cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    finally:
        cap.release()


def refine(path, hits, info, pts, pic):
    width, height = info['width'], info['height']
    candidates = []
    for score, x, y, w, h, frame in hits:
        if score < .55 or len(candidates) >= 4:
            break
        if any(abs(frame-f) < 10 for f, _ in candidates):
            continue
        x, y, w, h = [round(z*width/min(width, 320)) for z in (x, y, w, h)]
        left, top = max(0, x-w//2), max(0, y-h//2)
        right, bottom = min(width, x+w*2), min(height, y+h*2)
        variants = []
        for scale in np.linspace(.86, 1.14, 15):
            tw = round(w*scale)
            th = round(tw*pic.shape[0]/pic.shape[1])
            if tw <= right-left and th <= bottom-top:
                variants.append(cv2.resize(pic, (tw, th)))
        best = (-1,)
        for i, img in window(path, max(0, frame-5), min(len(pts), frame+6)):
            s, u, v, a, b = locate(img[top:bottom, left:right], variants)
            best = max(best, (s, i, left+u, top+v, a, b))
        candidates.append((frame, best))
    if not candidates:
        return None
    results = sorted((hit for _, hit in candidates), reverse=True)
    score, i, *rect = results[0]
    if score < .72:
        return None
    ambiguous = any(s >= score-.015 and abs(pts[j]-pts[i]) > .5 for s, j, *_ in results)
    return dict(frame=i, seconds=pts[i], box=rect, score=score, ambiguous=ambiguous)


def step(a, b, roi):
    # 从邻域的强边缘估计整体位移，避免把目标内部的闪烁当作运动。
    points = cv2.goodFeaturesToTrack(a, 150, .015, 5)
    if points is None or len(points) < 5:
        return None
    end, ok, _ = cv2.calcOpticalFlowPyrLK(a, b, points, None, maxLevel=1)
    valid = ok.ravel() > 0
    if valid.sum() < 5:
        return None
    matrix, mask = cv2.estimateAffinePartial2D(points[valid], end[valid], ransacReprojThreshold=1.5)
    if matrix is None or mask.sum() < 5 or mask.mean() < .5:
        return None
    warped = cv2.warpAffine(a, matrix, a.shape[::-1], borderMode=cv2.BORDER_REFLECT)
    return matrix, [round(float(x), 4) for x in (*matrix[:, 2], mask.mean(),
                        cv2.absdiff(a[roi], b[roi]).mean(), cv2.absdiff(warped[roi], b[roi]).mean())]


def track(path, pts, center, box, cuts, radius=6):
    x, y, w, h = box
    low = max([0, center-radius] + [i for i in cuts if i <= center])
    high = min([len(pts), center+radius+1] + [i for i in cuts if i > center])
    left, top = max(0, x-w//2), max(0, y-h//2)
    roi = np.s_[y-top:y-top+h, x-left:x-left+w]
    context = {i: img[top:y+h+h//2, left:x+w+w//2].copy() for i, img in window(path, low, high)}
    tiles = {i: img[roi] for i, img in context.items()}
    rows = []
    for direction in (-1, 1):
        point = np.array([w/2, h/2])
        i = center
        while i+direction in tiles:
            pair = step(context[i], context[i+direction], roi)
            if pair is None:
                break
            matrix, values = pair
            origin = np.array([x-left, y-top])
            point = matrix @ np.append(point+origin, 1.) - origin
            i += direction
            if not (0 <= point[0] < w and 0 <= point[1] < h):
                break
            rows.append([i, pts[i], *np.round(point + [x, y], 3).tolist(), *values])
    status = 'complete' if len(rows) == len(tiles)-1 else 'lost_or_occluded'
    return sorted(rows), tiles, status


def analyze(args, folder):
    info, pts = probe(args.video)
    pic = cv2.imdecode(np.fromfile(args.image, np.uint8), 0) if args.image else None
    if args.image and pic is None:
        raise ValueError('无效截图')
    report, hits = scan(args.video, info, pts, pic)
    if pic is None:
        return report
    match = report['match'] = refine(args.video, hits, info, pts, pic)
    if not match:
        return report
    i, box = match['frame'], match['box']
    if match['ambiguous']:
        return report
    report['track'], tiles, report['track_status'] = track(args.video, pts, i, box, report['cuts'])
    sheets = [tiles]
    if args.peer:
        other, times = probe(args.peer)
        if any(other[k] != info[k] for k in ('width', 'height')):
            raise ValueError('同源对比分辨率不同，改用独立扫描')
        target = pts[i]+args.offset
        j = min(range(len(times)), key=lambda f: abs(times[f]-target))
        if abs(times[j]-target) > .05:
            raise ValueError('对齐时间超出范围')
        peer, _ = scan(args.peer, other, times, None)
        report['peer_track'], second, report['peer_track_status'] = track(args.peer, times, j, box, peer['cuts'])
        report['peer_frame'] = j
        sheets.append(second)
    report['evidence'] = 'local.png'
    n = min(9, *(len(s) for s in sheets))
    rows = []
    for sheet in sheets:
        row = []
        for k in np.linspace(min(sheet), max(sheet), n).round().astype(int):
            tile = cv2.resize(sheet[k], (180, round(180*box[3]/box[2])))
            row.append(cv2.putText(tile, str(k), (4, 16), 0, .45, 255))
        rows.append(np.hstack(row))
    cv2.imencode('.png', np.vstack(rows))[1].tofile(folder/'local.png')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('video', type=Path)
    parser.add_argument('--out', type=Path, required=True, help='专用报告目录')
    parser.add_argument('--image', type=Path)
    parser.add_argument('--peer', type=Path, help='同源同构图的对照视频，需要 --image')
    parser.add_argument('--offset', type=float, default=0., help='对照片时间减主片时间，秒')
    args = parser.parse_args()
    if args.peer and not args.image:
        parser.error('--peer 需要 --image')
    global cv2, np
    import cv2
    import numpy as np
    cv2.setNumThreads(2)
    if sys.version_info < (3, 11):
        parser.error('需要 Python 3.11 或更高版本')
    key = hashlib.sha256(Path(__file__).read_bytes()+str(args.offset).encode())
    for path in (args.video, args.image, args.peer):
        if path:
            if not path.is_file():
                raise ValueError('输入必须是本地普通文件')
            with path.open('rb') as f:
                key.update(hashlib.file_digest(f, 'sha256').digest())
    out = args.out
    if out.exists():
        report = json.loads((out/'report.json').read_text(encoding='utf8'))
        if report['key'] != key.hexdigest() or ('evidence' in report and not (out/report['evidence']).is_file()):
            raise ValueError('已有目录内容不匹配，请选新目录')
    else:
        out.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
            folder = Path(tmp)/'result'
            folder.mkdir()
            try:
                report = analyze(args, folder)
            except cv2.error as exc:
                raise ValueError(f'图像处理失败：{exc.err}') from exc
            report.update(key=key.hexdigest(), version=1, offset=args.offset)
            (folder/'report.json').write_text(json.dumps(report, allow_nan=False), encoding='utf8')
            folder.rename(out)
    print(json.dumps(dict(frames=report['frames'], cuts=len(report['cuts']), gaps=len(report['gaps']),
                          repeats=len(report['repeats']), flashes=len(report['flashes']),
                          global_flashes=len(report['global_flashes']),
                          median=report['median'], match=report.get('match'))))


if __name__ == '__main__':
    if hasattr(signal, 'SIGBREAK'):
        signal.signal(signal.SIGBREAK, signal.default_int_handler)
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
    except (ImportError, OSError, ValueError, KeyError, IndexError, subprocess.SubprocessError) as exc:
        sys.exit(f'分析失败：{exc}')
