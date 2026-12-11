/**
 * Live 2D Pitch Renderer + mô phỏng chuyển động cầu thủ / bóng theo thời gian thực.
 *
 * Nguồn sự thật vẫn là server (tỉ số, sự kiện, ball_zone, tỉ lệ kiểm soát bóng).
 * File này chỉ mô phỏng phần hiển thị:
 *   - 22 cầu thủ tự di chuyển (giữ đội hình, dâng/lùi theo bóng, pressing, hỗ trợ chủ bóng).
 *   - Có chủ bóng thật: rê bóng, chuyền, bị cướp bóng; vị trí vùng bóng bám theo ball_zone,
 *     tỉ lệ kiểm soát bóng ảnh hưởng xác suất cướp bóng.
 *   - Khi server gửi sự kiện (buildup / sút / bàn thắng / penalty / phạt góc / đá phạt / lỗi...)
 *     thì một "kịch bản" ngắn điều khiển người liên quan nên hình trên sân luôn khớp bình luận.
 *   - Thời gian mô phỏng nhân với timeScale (theo tốc độ trận 10s→0.5s/phút) và dừng khi Tạm dừng.
 */
window.LivePitchRenderer = (function () {
    const W = 900;
    const H = 520;
    const PAD = 34;
    const GOAL_HALF = 36;

    const FORMATION_COORDS = {
        '4-3-3': [
            [0.06, 0.50], [0.22, 0.14], [0.20, 0.38], [0.20, 0.62], [0.22, 0.86],
            [0.44, 0.24], [0.42, 0.50], [0.44, 0.76], [0.68, 0.16], [0.68, 0.84], [0.72, 0.50]
        ],
        '4-2-3-1': [
            [0.06, 0.50], [0.22, 0.14], [0.20, 0.38], [0.20, 0.62], [0.22, 0.86],
            [0.37, 0.36], [0.37, 0.64], [0.56, 0.18], [0.58, 0.50], [0.56, 0.82], [0.74, 0.50]
        ],
        '4-4-2': [
            [0.06, 0.50], [0.22, 0.14], [0.20, 0.38], [0.20, 0.62], [0.22, 0.86],
            [0.46, 0.14], [0.44, 0.38], [0.44, 0.62], [0.46, 0.86], [0.70, 0.36], [0.70, 0.64]
        ],
        '5-3-2': [
            [0.06, 0.50], [0.28, 0.12], [0.19, 0.30], [0.18, 0.50], [0.19, 0.70],
            [0.28, 0.88], [0.46, 0.28], [0.44, 0.50], [0.46, 0.72], [0.70, 0.36], [0.70, 0.64]
        ],
        '3-5-2': [
            [0.06, 0.50], [0.20, 0.26], [0.18, 0.50], [0.20, 0.74],
            [0.42, 0.12], [0.38, 0.36], [0.46, 0.50], [0.38, 0.64], [0.42, 0.88], [0.70, 0.36], [0.70, 0.64]
        ],
        '3-4-3': [
            [0.06, 0.50], [0.20, 0.26], [0.18, 0.50], [0.20, 0.74],
            [0.44, 0.15], [0.42, 0.40], [0.42, 0.60], [0.44, 0.85], [0.68, 0.18], [0.68, 0.82], [0.73, 0.50]
        ],
        '4-3-2-1': [
            [0.06, 0.50], [0.22, 0.14], [0.20, 0.38], [0.20, 0.62], [0.22, 0.86],
            [0.39, 0.26], [0.37, 0.50], [0.39, 0.74], [0.58, 0.34], [0.58, 0.66], [0.74, 0.50]
        ],
        '5-4-1': [
            [0.06, 0.50], [0.26, 0.12], [0.19, 0.30], [0.18, 0.50], [0.19, 0.70],
            [0.26, 0.88], [0.46, 0.18], [0.44, 0.40], [0.44, 0.60], [0.46, 0.82], [0.70, 0.50]
        ]
    };

    // ---------------------------------------------------------------- trạng thái
    let canvas = null;
    let ctx = null;
    let dpr = 1;
    let homePlayers = [];
    let awayPlayers = [];
    let homeFormation = '4-3-3';
    let awayFormation = '4-3-3';

    let anchorX = W / 2;       // tâm vùng diễn biến (từ ball_zone của server)
    let possPct = 50;          // % kiểm soát bóng của đội nhà (từ server)
    let possHome = true;       // đội đang cầm bóng
    let timeScale = 1;
    let paused = false;
    let phase = 'live';        // 'live' | 'break' (nghỉ giữa hiệp / hết trận)

    let lastTs = null;
    let animPhase = 0;
    let simTime = 0;           // giây mô phỏng (đã nhân timeScale)
    let decisionTimer = 0.9;
    let stealTimer = 0.4;
    let freeze = 0;            // đang dừng bóng (phạm lỗi, VAR...)
    let setPiece = null;       // { isHome, until } - dồn người vào vòng cấm
    let attackBias = null;     // { isHome, until } - đội đang tổ chức tấn công
    let holdBall = false;      // bóng nằm trong lưới (ăn mừng): không ai được nhặt
    let seq = null;            // kịch bản đang chạy { steps, i, started, t, critical }
    const seqQueue = [];

    const ball = { x: W / 2, y: H / 2, z: 0, owner: null, flight: null, trail: [] };
    let particles = [];
    let bannerTimer = null;

    // ---------------------------------------------------------------- tiện ích
    const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
    const dist = (ax, ay, bx, by) => Math.hypot(ax - bx, ay - by);
    const rand = (a, b) => a + Math.random() * (b - a);
    const teamOf = (h) => (h ? homePlayers : awayPlayers);
    const dirOf = (h) => (h ? 1 : -1);
    const attackGoalX = (h) => (h ? W - PAD : PAD);
    const ownGoalX = (h) => (h ? PAD : W - PAD);
    const liveOf = (h) => teamOf(h).filter((p) => !p.off);

    function shortName(full) {
        if (!full) return '';
        const parts = full.trim().split(' ');
        return parts[parts.length - 1].slice(0, 9);
    }

    function segDist(px, py, ax, ay, bx, by) {
        const dx = bx - ax, dy = by - ay;
        const l2 = dx * dx + dy * dy;
        if (l2 === 0) return dist(px, py, ax, ay);
        const t = clamp(((px - ax) * dx + (py - ay) * dy) / l2, 0, 1);
        return dist(px, py, ax + t * dx, ay + t * dy);
    }

    function keeperOf(h) {
        const l = teamOf(h);
        return (l[0] && !l[0].off) ? l[0] : (l.find((p) => p.position === 'GK' && !p.off) || l[0]);
    }

    function findPlayer(name, preferHome) {
        if (!name) return null;
        const search = (h) => teamOf(h).find((p) => p.name === name);
        return search(preferHome) || search(!preferHome) || null;
    }

    // ---------------------------------------------------------------- khởi tạo / đồng bộ
    function init(canvasId, matchState) {
        canvas = document.getElementById(canvasId);
        if (!canvas) return;
        ctx = canvas.getContext('2d');
        dpr = Math.min(2, window.devicePixelRatio || 1);
        canvas.width = W * dpr;
        canvas.height = H * dpr;
        homeFormation = matchState.home_formation || '4-3-3';
        awayFormation = matchState.away_formation || '4-3-3';
        syncPlayers(matchState.home_players || [], matchState.away_players || []);
        homePlayers.concat(awayPlayers).forEach((p) => { p.x = p.baseX; p.y = p.baseY; });
        if (matchState.finished || matchState.phase === 'halftime' || matchState.phase === 'finished') {
            phase = 'break';
        } else {
            phase = 'live';
            kickoff(true);
        }
        requestAnimationFrame(loop);
    }

    function applyInfo(p, info, i, coords, isHome) {
        const c = coords[i] || [0.4, 0.5];
        const nx = c[0], ny = c[1];
        p.id = info.id;
        p.name = info.name;
        p.position = info.position;
        p.overall = info.overall || 72;
        p.stamina = info.stamina !== undefined ? info.stamina : 100;
        p.goals = info.goals || 0;
        p.yellow_cards = info.yellow_cards || 0;
        p.red_cards = info.red_cards || 0;
        p.label = shortName(info.name);
        p.nx = nx;
        p.baseX = PAD + (isHome ? nx : 1 - nx) * (W - PAD * 2);
        p.baseY = PAD + (isHome ? ny : 1 - ny) * (H - PAD * 2);
        p.role = i === 0 ? 'GK' : (nx < 0.30 ? 'DF' : (nx < 0.60 ? 'MF' : 'FW'));
        p.off = p.red_cards > 0;
        p.isHome = isHome;
    }

    function syncTeam(list, infos, coords, isHome) {
        const n = Math.min(11, infos.length);
        for (let i = 0; i < n; i++) {
            let p = list[i];
            const fresh = !p;
            if (fresh) {
                p = { x: 0, y: 0, vx: 0, vy: 0, tx: 0, ty: 0, spd: 1, force: null, carryUntil: 0, carryX: 0, carryY: 0 };
                list[i] = p;
            }
            applyInfo(p, infos[i], i, coords, isHome);
            if (fresh) { p.x = p.baseX; p.y = p.baseY; }
        }
        list.length = n;
    }

    // Cập nhật IN-PLACE để các kịch bản / chủ bóng đang giữ tham chiếu không bị mất.
    function syncPlayers(hList, aList) {
        syncTeam(homePlayers, hList, FORMATION_COORDS[homeFormation] || FORMATION_COORDS['4-3-3'], true);
        syncTeam(awayPlayers, aList, FORMATION_COORDS[awayFormation] || FORMATION_COORDS['4-3-3'], false);
    }

    function setFormation(fmt) {
        homeFormation = fmt || '4-3-3';
        const infos = homePlayers.map((p) => ({
            id: p.id, name: p.name, position: p.position, overall: p.overall, stamina: p.stamina,
            goals: p.goals, yellow_cards: p.yellow_cards, red_cards: p.red_cards
        }));
        syncTeam(homePlayers, infos, FORMATION_COORDS[homeFormation] || FORMATION_COORDS['4-3-3'], true);
    }

    function setBallZone(zone) {
        anchorX = PAD + clamp(zone, 6, 94) / 100 * (W - PAD * 2);
    }

    function setPossession(pct) {
        if (typeof pct === 'number' && !isNaN(pct)) possPct = clamp(pct, 20, 80);
    }

    // msPerMinute: số mili-giây thật cho 1 phút trận (3000 = tốc độ mặc định)
    function setTimeScale(msPerMinute) {
        const ratio = 3000 / Math.max(300, msPerMinute || 3000);
        timeScale = clamp(Math.pow(ratio, 0.7), 0.45, 3.5);
    }

    function setPaused(flag) {
        paused = !!flag;
    }

    function setPhase(ph) {
        const toBreak = (ph === 'halftime' || ph === 'finished');
        if (toBreak && phase !== 'break') {
            phase = 'break';
            seq = null;
            seqQueue.length = 0;
            ball.flight = null;
            ball.owner = null;
            homePlayers.concat(awayPlayers).forEach((p) => { p.force = null; });
            holdBall = false;
            attackBias = null;
            setPiece = null;
            freeze = 0;
        } else if (!toBreak && phase === 'break') {
            phase = 'live';
            kickoff(!possHome);
        }
    }

    // ---------------------------------------------------------------- bóng
    function launch(x1, y1, dur, onEnd, kind, target) {
        ball.owner = null;
        ball.flight = {
            x0: ball.x, y0: ball.y, x1, y1,
            dur: Math.max(0.08, dur), t: 0,
            onEnd: onEnd || null, kind: kind || 'pass',
            target: target || null, tracks: null
        };
        return ball.flight;
    }

    function gain(p) {
        if (!p) return;
        ball.owner = p;
        ball.flight = null;
        possHome = p.isHome;
        decisionTimer = rand(0.45, 0.9);
        stealTimer = 0.4;
        p.carryUntil = 0;
    }

    function passTo(to, kind) {
        const d = dist(ball.x, ball.y, to.x, to.y);
        const dur = clamp(d / 400, 0.16, 1.0);
        const f = launch(to.x + to.vx * dur * 0.35, to.y + to.vy * dur * 0.35, dur, () => gain(to), kind || 'pass', to);
        f.tracks = to;
        return f;
    }

    function kickoff(h) {
        possHome = h;
        ball.flight = null;
        ball.owner = null;
        ball.x = W / 2;
        ball.y = H / 2;
        ball.trail.length = 0;
        holdBall = false;
        attackBias = null;
        setPiece = null;
        freeze = 0;
        decisionTimer = 0.9;
        const starter = liveOf(h)
            .filter((p) => p.role !== 'GK')
            .sort((a, b) => dist(a.baseX, a.baseY, W / 2, H / 2) - dist(b.baseX, b.baseY, W / 2, H / 2))[0];
        if (starter) passTo(starter);
    }

    function updateBall(dt) {
        if (phase === 'break') {
            ball.x += (W / 2 - ball.x) * Math.min(1, dt * 2);
            ball.y += (H / 2 - ball.y) * Math.min(1, dt * 2);
            ball.z = 0;
            return;
        }
        const f = ball.flight;
        if (f) {
            if (f.tracks) { f.x1 = f.tracks.x; f.y1 = f.tracks.y; }
            f.t += dt;
            const k = Math.min(1, f.t / f.dur);
            const e = f.kind === 'shot' ? k : (1 - Math.pow(1 - k, 1.6));
            ball.x = f.x0 + (f.x1 - f.x0) * e;
            ball.y = f.y0 + (f.y1 - f.y0) * e;
            const arc = f.kind === 'cross' ? 26 : (f.kind === 'shot' ? 7 : 5);
            ball.z = Math.sin(Math.PI * k) * arc;
            if (k >= 1) {
                const cb = f.onEnd;
                ball.flight = null;
                ball.z = 0;
                if (cb) cb();
            }
        } else if (ball.owner) {
            const o = ball.owner;
            if (o.off) {
                const mate = liveOf(o.isHome).filter((p) => p !== o && p.role !== 'GK')
                    .sort((a, b) => dist(a.x, a.y, o.x, o.y) - dist(b.x, b.y, o.x, o.y))[0];
                if (mate) gain(mate); else ball.owner = null;
            } else {
                const sp = Math.hypot(o.vx, o.vy);
                const fx = sp > 4 ? o.vx / sp : dirOf(o.isHome);
                const fy = sp > 4 ? o.vy / sp : 0;
                const tx = o.x + fx * 10;
                const ty = o.y + fy * 10 + 3;
                const a = Math.min(1, dt * 16);
                ball.x += (tx - ball.x) * a;
                ball.y += (ty - ball.y) * a;
                ball.z = 0;
            }
        } else if (!holdBall) {
            // Không ai giữ bóng và không bay: giao cho người gần nhất để không bao giờ "mất bóng".
            const all = homePlayers.concat(awayPlayers).filter((p) => !p.off);
            const near = all.sort((a, b) => dist(a.x, a.y, ball.x, ball.y) - dist(b.x, b.y, ball.x, ball.y))[0];
            if (near) {
                if (dist(near.x, near.y, ball.x, ball.y) < 40) gain(near);
                else passTo(near);
            }
        }
        ball.trail.push({ x: ball.x, y: ball.y - ball.z });
        if (ball.trail.length > 10) ball.trail.shift();
    }

    // ---------------------------------------------------------------- AI chủ bóng
    function stealChance(ownerIsHome) {
        const own = ownerIsHome ? possPct : 100 - possPct;
        return clamp(0.2 * ((100 - own) / own), 0.08, 0.4);
    }

    function aiOwner(dt) {
        const o = ball.owner;
        if (!o || ball.flight) return;
        decisionTimer -= dt;
        stealTimer -= dt;

        const opps = liveOf(!o.isHome);
        if (stealTimer <= 0) {
            stealTimer = 0.35;
            let near = null, nd = 1e9;
            opps.forEach((q) => {
                if (q.role === 'GK') return;
                const d = dist(q.x, q.y, o.x, o.y);
                if (d < nd) { nd = d; near = q; }
            });
            if (near && nd < 17 && Math.random() < stealChance(o.isHome) * (near.overall / Math.max(40, o.overall))) {
                gain(near);
                return;
            }
        }
        if (decisionTimer <= 0) ownerDecide(o);
    }

    function ownerDecide(o) {
        const h = o.isHome;
        const dir = dirOf(h);
        const biased = attackBias && attackBias.isHome === h && simTime < attackBias.until;
        const remaining = (attackGoalX(h) - o.x) * dir;
        const mates = liveOf(h).filter((p) => p !== o);
        const opps = liveOf(!h);

        const dribbleP = biased ? 0.62 : (remaining > 150 ? 0.28 : 0.1);
        if (o.role !== 'GK' && Math.random() < dribbleP && !(biased && remaining < 110)) {
            const stop = biased ? 110 : 60;
            o.carryX = clamp(o.x + dir * rand(45, 90), PAD + 10, W - PAD - 10);
            if ((attackGoalX(h) - o.carryX) * dir < stop) o.carryX = attackGoalX(h) - dir * stop;
            o.carryY = clamp(o.y + (H / 2 - o.y) * 0.25 + rand(-40, 40), PAD + 14, H - PAD - 14);
            o.carryUntil = simTime + rand(0.6, 1.1);
            decisionTimer = rand(0.6, 1.1);
            return;
        }

        let best = null, bestScore = -1e9, bestLane = 40;
        mates.forEach((m) => {
            const d = dist(o.x, o.y, m.x, m.y);
            if (d < 40 || d > 340) return;
            const fwd = (m.x - o.x) * dir;
            let open = 80, lane = 60;
            opps.forEach((q) => {
                open = Math.min(open, dist(m.x, m.y, q.x, q.y));
                lane = Math.min(lane, segDist(q.x, q.y, o.x, o.y, m.x, m.y));
            });
            const score = fwd * (biased ? 0.8 : 0.45) + open * 0.7 + lane * 0.8
                - Math.abs(m.x - anchorX) * 0.12
                - (d > 220 ? (d - 220) * 0.6 : 0)
                - (m.role === 'GK' ? 60 : 0)
                + rand(0, 45);
            if (score > bestScore) { bestScore = score; best = m; bestLane = lane; }
        });

        if (!best) {
            o.carryX = clamp(o.x + dir * 40, PAD + 10, W - PAD - 10);
            o.carryY = clamp(o.y + rand(-30, 30), PAD + 14, H - PAD - 14);
            o.carryUntil = simTime + 0.6;
            decisionTimer = 0.7;
            return;
        }

        const okP = clamp(0.58 + bestLane * 0.007 + (o.overall - 70) * 0.003, 0.45, 0.95);
        if (Math.random() < okP) {
            passTo(best);
        } else {
            // Chuyền hỏng: đối thủ gần đường chuyền nhất cắt bóng
            const thief = opps.filter((q) => q.role !== 'GK')
                .sort((a, b) => segDist(a.x, a.y, o.x, o.y, best.x, best.y) - segDist(b.x, b.y, o.x, o.y, best.x, best.y))[0];
            passTo(thief || best);
        }
    }

    // ---------------------------------------------------------------- di chuyển cầu thủ
    function computeTargets(h) {
        const list = teamOf(h);
        const dir = dirOf(h);
        const attacking = possHome === h;
        const biased = attackBias && attackBias.isHome === h && simTime < attackBias.until;
        const crowd = setPiece && simTime < setPiece.until ? setPiece : null;
        const refX = ball.x * 0.55 + anchorX * 0.45;
        const fl = ball.flight;
        const owner = ball.owner;
        const ownerMine = owner && owner.isHome === h;

        let chaser = null, cover = null;
        if (!attacking || (fl && fl.target && fl.target.isHome !== h)) {
            const cands = list.filter((p) => !p.off && p.role !== 'GK')
                .sort((a, b) => dist(a.x, a.y, ball.x, ball.y) - dist(b.x, b.y, ball.x, ball.y));
            chaser = cands[0] || null;
            cover = cands[1] || null;
        }

        let supports = [];
        if (ownerMine) {
            supports = list.filter((p) => !p.off && p !== owner && p.role !== 'GK')
                .sort((a, b) => dist(a.x, a.y, owner.x, owner.y) - dist(b.x, b.y, owner.x, owner.y))
                .slice(0, 2);
        }

        list.forEach((p, i) => {
            p.spd = 1;
            if (p.off) { p.tx = p.x; p.ty = p.y; return; }
            if (phase === 'break') { p.tx = p.baseX; p.ty = p.baseY; p.spd = 0.8; return; }
            if (p.force) { p.tx = p.force.x; p.ty = p.force.y; p.spd = p.force.boost || 1.6; return; }
            if (freeze > 0) { p.tx = p.x; p.ty = p.y; return; }

            if (p === owner) {
                if (simTime < p.carryUntil) { p.tx = p.carryX; p.ty = p.carryY; p.spd = 0.92; }
                else { p.tx = p.x; p.ty = p.y; p.spd = 0.3; }
                return;
            }

            if (p.role === 'GK') {
                p.tx = ownGoalX(h) + dir * 18;
                p.ty = H / 2 + clamp((ball.y - H / 2) * 0.28, -48, 48);
                p.spd = 0.8;
                return;
            }

            if (fl && fl.target === p) { p.tx = fl.x1; p.ty = fl.y1; p.spd = 1.25; return; }

            if (p === chaser) {
                p.tx = ball.x - dir * 4;
                p.ty = ball.y;
                p.spd = 1.2;
                return;
            }
            if (p === cover) {
                p.tx = (ball.x + ownGoalX(h)) / 2;
                p.ty = ball.y * 0.7 + (H / 2) * 0.3;
                p.spd = 1.0;
                return;
            }

            const si = supports.indexOf(p);
            if (si !== -1 && owner) {
                p.tx = clamp(owner.x + dir * (62 + si * 30), PAD + 14, W - PAD - 14);
                p.ty = clamp(owner.y + (si === 0 ? -72 : 72), PAD + 14, H - PAD - 14);
                p.spd = 1.1;
                return;
            }

            if (crowd) {
                if (crowd.isHome === h && (p.role === 'FW' || p.role === 'MF' || i % 2 === 0)) {
                    p.tx = attackGoalX(h) - dir * (46 + (i % 4) * 22);
                    p.ty = H / 2 + ((i % 5) - 2) * 34;
                    p.spd = 1.15;
                    return;
                }
                if (crowd.isHome !== h && p.role !== 'FW') {
                    p.tx = ownGoalX(h) + dir * (40 + (i % 4) * 20);
                    p.ty = H / 2 + ((i % 5) - 2) * 32;
                    p.spd = 1.1;
                    return;
                }
            }

            // Khối đội hình dịch theo bóng
            const f = p.role === 'DF' ? 0.5 : (p.role === 'MF' ? 0.72 : 0.88);
            let tx = p.baseX + (refX - W / 2) * f;
            if (attacking) tx += dir * (p.role === 'FW' ? 36 : (p.role === 'MF' ? 20 : 8)) + (biased ? dir * (p.role === 'DF' ? 8 : 26) : 0);
            else tx -= dir * (p.role === 'FW' ? 14 : (p.role === 'MF' ? 8 : 0));
            const ty = p.baseY + (ball.y - H / 2) * 0.2 + Math.sin(animPhase * 0.02 + i * 1.3) * 6;
            p.tx = clamp(tx, PAD + 14, W - PAD - 14);
            p.ty = clamp(ty, PAD + 14, H - PAD - 14);
        });
    }

    function movePlayer(p, dt) {
        const dx = p.tx - p.x;
        const dy = p.ty - p.y;
        const d = Math.hypot(dx, dy);
        const stam = clamp((p.stamina !== undefined ? p.stamina : 100) / 100, 0.3, 1);
        const maxS = (40 + (p.overall || 72) * 0.5) * (0.8 + 0.2 * stam) * p.spd;
        const want = Math.min(maxS, d * 3.2);
        const dvx = d > 0.5 ? (dx / d) * want : 0;
        const dvy = d > 0.5 ? (dy / d) * want : 0;
        const a = Math.min(1, dt * 5.5);
        p.vx += (dvx - p.vx) * a;
        p.vy += (dvy - p.vy) * a;
        p.x = clamp(p.x + p.vx * dt, PAD + 6, W - PAD - 6);
        p.y = clamp(p.y + p.vy * dt, PAD + 6, H - PAD - 6);
    }

    function separate(all) {
        for (let i = 0; i < all.length; i++) {
            const a = all[i];
            if (a.off) continue;
            for (let j = i + 1; j < all.length; j++) {
                const b = all[j];
                if (b.off) continue;
                const dx = b.x - a.x, dy = b.y - a.y;
                const d = Math.hypot(dx, dy);
                if (d > 0.01 && d < 19) {
                    const push = (19 - d) * 0.25;
                    const nx = dx / d, ny = dy / d;
                    a.x -= nx * push; a.y -= ny * push;
                    b.x += nx * push; b.y += ny * push;
                }
            }
        }
    }

    function updatePlayers(dt) {
        computeTargets(true);
        computeTargets(false);
        const all = homePlayers.concat(awayPlayers);
        all.forEach((p) => movePlayer(p, dt));
        separate(all);
    }

    // ---------------------------------------------------------------- kịch bản theo sự kiện
    function runSeq(dt) {
        if (!seq) {
            if (!seqQueue.length) return;
            seq = Object.assign({ i: 0, started: false, t: 0 }, seqQueue.shift());
        } else if (!seq.critical && seqQueue.some((s) => s.critical)) {
            // Có việc quan trọng đang chờ: bỏ kịch bản phụ đang chạy
            const cur = seq.steps[seq.i];
            if (cur && cur.end) cur.end();
            seq = null;
            return;
        }
        const st = seq.steps[seq.i];
        if (!seq.started) { if (st.begin) st.begin(); seq.started = true; seq.t = 0; }
        seq.t += dt;
        // seq.t > 4: bước nào kẹt quá 4 giây mô phỏng thì bỏ qua để trận không bị đứng hình
        const done = st.update ? (st.update(dt, seq.t) || seq.t > 4) : true;
        if (done) {
            if (st.end) st.end();
            seq.i++;
            seq.started = false;
            if (seq.i >= seq.steps.length) seq = null;
        }
    }

    function enqueue(steps, critical) {
        if (!steps || !steps.length) return;
        if (!critical && (seq || seqQueue.length >= 2)) return;
        if (seqQueue.length >= 4) seqQueue.shift();
        seqQueue.push({ steps, critical: !!critical });
    }

    const S = {
        wait: (sec) => ({ update: (dt, t) => t >= sec }),
        freeze: (sec) => ({
            begin() { freeze = sec; },
            update: (dt, t) => t >= sec,
            end() { freeze = 0; }
        }),
        // Bóng bay tới người chơi p rồi p giữ bóng
        take: (p) => ({
            begin() {
                if (!p) return;
                if (ball.owner === p && !ball.flight) { this.skip = true; return; }
                const d = dist(ball.x, ball.y, p.x, p.y);
                const f = launch(p.x, p.y, clamp(d / 480, 0.12, 0.5), () => gain(p), 'pass', p);
                f.tracks = p;
            },
            update() { return !p || this.skip || (ball.owner === p && !ball.flight); }
        }),
        carryTo: (p, x, y, maxSec, boost) => ({
            begin() { if (p) p.force = { x: clamp(x, PAD + 8, W - PAD - 8), y: clamp(y, PAD + 8, H - PAD - 8), boost: boost || 2.2 }; },
            update(dt, t) { return !p || dist(p.x, p.y, p.force ? p.force.x : p.x, p.force ? p.force.y : p.y) < 12 || t >= maxSec; },
            end() { if (p) p.force = null; }
        }),
        attack: (h, sec) => ({ begin() { attackBias = { isHome: h, until: simTime + sec }; possHome = h; } }),
        crowd: (h, sec) => ({ begin() { setPiece = { isHome: h, until: simTime + sec }; possHome = h; } }),
        // Sút: outcome = goal | save | wood | wide
        shoot: (p, outcome, fromSpot) => ({
            begin() {
                if (!p) { this.skip = true; return; }
                const h = p.isHome;
                const line = attackGoalX(h);
                const out = dirOf(h);
                const defKeeper = keeperOf(!h);
                let ty = H / 2 + rand(-26, 26);
                let tx = line + out * 12;
                if (outcome === 'save') { tx = line - out * 6; ty = H / 2 + rand(-30, 30); }
                if (outcome === 'wood') { tx = line; ty = H / 2 + (Math.random() < 0.5 ? -1 : 1) * GOAL_HALF; }
                if (outcome === 'wide') { tx = line + out * 10; ty = H / 2 + (Math.random() < 0.5 ? -1 : 1) * rand(GOAL_HALF + 16, GOAL_HALF + 70); }
                const d = dist(ball.x, ball.y, tx, ty);
                const dur = clamp(d / (fromSpot ? 520 : 640), 0.18, 0.6);

                if (defKeeper) {
                    if (outcome === 'goal') {
                        // Thủ môn bay người nhưng chậm một nhịp
                        defKeeper.force = { x: line - out * 12, y: clamp(ty + (ty > H / 2 ? -26 : 26), H / 2 - 44, H / 2 + 44), boost: 2.4 };
                    } else {
                        defKeeper.force = { x: line - out * 12, y: clamp(ty, H / 2 - 44, H / 2 + 44), boost: 3.4 };
                    }
                }
                const onEnd = () => {
                    if (defKeeper) defKeeper.force = null;
                    if (outcome === 'goal') {
                        spawnBurst(tx, ty, '#facc15', 36);
                        spawnBurst(tx, ty, h ? '#10b981' : '#f43f5e', 24);
                        ball.owner = null;
                        holdBall = true;
                    } else if (outcome === 'save') {
                        spawnBurst(tx, ty, '#38bdf8', 14);
                        if (defKeeper) gain(defKeeper); else ball.owner = null;
                    } else if (outcome === 'wood') {
                        spawnBurst(tx, ty, '#fb923c', 18);
                        const rx = line - out * rand(50, 90);
                        const ry = clamp(ty + (ty > H / 2 ? 1 : -1) * rand(40, 90), PAD + 20, H - PAD - 20);
                        const near = liveOf(!h).filter((q) => q.role !== 'GK')
                            .sort((a, b) => dist(a.x, a.y, rx, ry) - dist(b.x, b.y, rx, ry))[0];
                        launch(rx, ry, 0.35, () => { if (near) gain(near); }, 'pass', near || null);
                    } else {
                        // Sút ra ngoài: thủ môn phát bóng lên
                        if (defKeeper) {
                            ball.x = line + out * 14;
                            launch(defKeeper.x, defKeeper.y, 0.5, () => gain(defKeeper), 'pass', defKeeper);
                        } else {
                            ball.owner = null;
                        }
                    }
                };
                this.landed = false;
                const f = launch(tx, ty, dur, () => { this.landed = true; onEnd(); }, 'shot', null);
                void f;
            },
            update() { return this.skip || this.landed; }
        }),
        celebrate: (p, h) => ({
            begin() {
                if (p) {
                    p.force = { x: attackGoalX(h) - dirOf(h) * 95, y: p.y < H / 2 ? PAD + 26 : H - PAD - 26, boost: 1.5 };
                }
            },
            update: (dt, t) => t >= 1.7,
            end() {
                if (p) p.force = null;
                kickoff(!h);
            }
        }),
        // Tạt / chuyền dài vào vòng cấm
        cross: (h) => ({
            begin() {
                const tx = attackGoalX(h) - dirOf(h) * rand(55, 90);
                const ty = H / 2 + rand(-45, 45);
                const near = liveOf(h).filter((q) => q.role !== 'GK' && q !== ball.owner)
                    .sort((a, b) => dist(a.x, a.y, tx, ty) - dist(b.x, b.y, tx, ty))[0];
                this.done = false;
                launch(tx, ty, 0.7, () => { if (near) gain(near); this.done = true; }, 'cross', near || null);
            },
            update() { return this.done; }
        })
    };

    function spotFor(h, distMeters) {
        const px = clamp((typeof distMeters === 'number' ? distMeters : 20) * 6, 50, 210);
        return { x: attackGoalX(h) - dirOf(h) * px, y: H / 2 + rand(-55, 55) };
    }

    function defaultShooter(h) {
        const fw = liveOf(h).filter((p) => p.role === 'FW');
        return fw[Math.floor(Math.random() * fw.length)] || liveOf(h).find((p) => p.role !== 'GK') || null;
    }

    function runEvent(type, d, isHome) {
        if (phase !== 'live') return;
        const dir = dirOf(isHome);
        const finishSteps = (p, outcome, spotDist, fromSpot) => {
            const shooter = p || defaultShooter(isHome);
            if (!shooter) return null;
            const spot = spotFor(isHome, spotDist);
            const steps = [
                S.take(shooter),
                S.carryTo(shooter, spot.x, spot.y, 0.9, 3.4),
                S.shoot(shooter, outcome, fromSpot)
            ];
            if (outcome === 'goal') steps.push(S.celebrate(shooter, isHome));
            return steps;
        };

        switch (type) {
            case 'buildup': {
                const passer = findPlayer(d.passer, isHome);
                const receiver = findPlayer(d.receiver, isHome);
                if (!passer || !receiver) break;
                enqueue([S.take(passer), S.take(receiver), S.attack(isHome, 6)], false);
                break;
            }
            case 'goal': {
                const steps = finishSteps(findPlayer(d.shooter, isHome), 'goal', d.dist, false);
                if (steps) enqueue(steps, true);
                break;
            }
            case 'shot_miss': {
                const outcome = d.woodwork ? 'wood' : (d.target ? 'save' : 'wide');
                const steps = finishSteps(findPlayer(d.shooter, isHome), outcome, d.dist, false);
                if (steps) enqueue(steps, true);
                break;
            }
            case 'penalty_kick': {
                const taker = findPlayer(d.taker, isHome) || defaultShooter(isHome);
                if (!taker) break;
                const spotX = attackGoalX(isHome) - dir * 94;
                const steps = [
                    S.take(taker),
                    S.carryTo(taker, spotX - dir * 14, H / 2, 1.0, 3.4),
                    S.wait(0.35),
                    S.shoot(taker, d.is_goal ? 'goal' : 'save', true)
                ];
                if (d.is_goal) steps.push(S.celebrate(taker, isHome));
                enqueue(steps, true);
                break;
            }
            case 'corner_kick': {
                const taker = findPlayer(d.taker, isHome) || defaultShooter(isHome);
                if (!taker) break;
                const cy = d.side === 'top' ? PAD + 6 : H - PAD - 6;
                enqueue([
                    S.crowd(isHome, 5),
                    S.take(taker),
                    S.carryTo(taker, attackGoalX(isHome) - dir * 6, cy, 1.0, 3.2),
                    S.wait(0.5),
                    S.cross(isHome)
                ], false);
                break;
            }
            case 'free_kick': {
                const taker = findPlayer(d.taker, isHome) || defaultShooter(isHome);
                if (!taker) break;
                const spot = spotFor(isHome, d.dist);
                enqueue([
                    S.crowd(isHome, 4),
                    S.take(taker),
                    S.carryTo(taker, spot.x - dir * 20, spot.y, 0.9, 3.0),
                    S.wait(0.4),
                    S.cross(isHome)
                ], false);
                break;
            }
            case 'foul': {
                const victim = findPlayer(d.victim, !isHome);
                const steps = [S.freeze(1.2)];
                if (victim) steps.push(S.take(victim));
                enqueue(steps, false);
                break;
            }
            case 'yellow_card':
            case 'red_card':
                enqueue([S.freeze(1.1)], false);
                break;
            case 'penalty_call':
            case 'var_check':
                enqueue([S.freeze(1.8)], false);
                break;
            case 'dribble_success': {
                const dr = findPlayer(d.dribbler, isHome);
                if (!dr) break;
                enqueue([
                    S.take(dr),
                    S.carryTo(dr, dr.x + dir * 85, dr.y + rand(-30, 30), 0.8, 2.3),
                    S.attack(isHome, 4)
                ], false);
                break;
            }
            case 'dribble_tackle': {
                const df = findPlayer(d.defender, !isHome);
                if (df) enqueue([S.take(df)], false);
                break;
            }
            default:
                break;
        }
    }

    // ---------------------------------------------------------------- hiệu ứng / banner
    function spawnBurst(x, y, color, count = 24) {
        for (let i = 0; i < count; i++) {
            const angle = (Math.PI * 2 * i) / count + Math.random() * 0.3;
            const speed = 1.5 + Math.random() * 4.5;
            particles.push({
                x, y,
                vx: Math.cos(angle) * speed,
                vy: Math.sin(angle) * speed,
                life: 1.0,
                color
            });
        }
    }

    function showBanner(title, sub, borderColor = '#facc15', durationMs = 2400) {
        const box = document.getElementById('pitchBanner');
        const tEl = document.getElementById('pitchBannerTitle');
        const sEl = document.getElementById('pitchBannerSub');
        if (!box || !tEl || !sEl) return;
        tEl.textContent = title;
        tEl.style.color = borderColor;
        sEl.textContent = sub;
        box.style.borderColor = borderColor;
        box.classList.add('show');
        if (bannerTimer) clearTimeout(bannerTimer);
        bannerTimer = setTimeout(() => box.classList.remove('show'), durationMs);
    }

    function triggerEventAnimation(ev) {
        const type = ev.event_type || ev.type || '';
        const d = ev.data || {};
        const isHome = d.is_home !== undefined ? d.is_home : true;

        // Banner (hiển thị ngay khi sự kiện xảy ra)
        if (type === 'goal') {
            showBanner(`⚽ VÀOOO! (${ev.minute_label})`, `${d.shooter || 'Cầu thủ'} lập công! Tỉ số ${d.score || ''}`, '#10b981', 3200);
        } else if (type === 'shot_miss') {
            if (d.woodwork) {
                showBanner(`💥 DỘI KHUNG GỖ! (${ev.minute_label})`, `${d.shooter || 'Cầu thủ'} dứt điểm đập xà/cột!`, '#fb923c', 2200);
            } else if (d.target) {
                showBanner(`🧤 CỨU THUA XUẤT SẮC!`, `Thủ môn cản phá cú sút của ${d.shooter || 'đối phương'}`, '#38bdf8', 1900);
            }
        } else if (type === 'penalty_kick') {
            if (d.is_goal) {
                showBanner(`🎯 PENALTY THÀNH CÔNG!`, `${d.taker} đánh bại ${d.gk}!`, '#10b981', 2800);
            } else {
                showBanner(`🧤 CẢN PHÁ PENALTY!`, `${d.gk} đẩy cú sút 11m của ${d.taker}!`, '#38bdf8', 2500);
            }
        } else if (type === 'red_card') {
            showBanner(`🟥 THẺ ĐỎ! (${ev.minute_label})`, `${d.player} (${d.team}) bị truất quyền thi đấu!`, '#ef4444', 2800);
        } else if (type === 'yellow_card') {
            showBanner(`🟨 THẺ VÀNG (${ev.minute_label})`, `Cảnh cáo ${d.player} (${d.team})`, '#eab308', 1800);
        } else if (type === 'var_check') {
            const ok = d.decision === 'confirmed';
            showBanner(`🖥️ VAR: ${ok ? 'XÁC NHẬN' : 'TỪ CHỐI'}!`, `${d.player || ''} — ${ok ? 'Quyết định hợp lệ' : 'Lỗi việt vị'}`, ok ? '#10b981' : '#ef4444', 2600);
        } else if (type === 'injury_time') {
            showBanner(`⏱️ BÙ GIỜ +${d.extra_minutes} PHÚT`, `Trọng tài bàn giơ bảng điện tử Hiệp ${d.half}`, '#4ade80', 2200);
        }

        // Điều khiển cầu thủ / bóng cho khớp sự kiện
        runEvent(type, d, isHome);
    }

    // ---------------------------------------------------------------- vẽ
    function drawPitch() {
        const stripes = 10;
        const sw = W / stripes;
        for (let i = 0; i < stripes; i++) {
            ctx.fillStyle = i % 2 === 0 ? '#166534' : '#15803d';
            ctx.fillRect(i * sw, 0, sw + 1, H);
        }

        ctx.strokeStyle = 'rgba(255, 255, 255, 0.72)';
        ctx.lineWidth = 2;
        ctx.strokeRect(PAD, PAD, W - PAD * 2, H - PAD * 2);
        ctx.beginPath();
        ctx.moveTo(W / 2, PAD);
        ctx.lineTo(W / 2, H - PAD);
        ctx.stroke();

        ctx.beginPath();
        ctx.arc(W / 2, H / 2, 62, 0, Math.PI * 2);
        ctx.stroke();
        ctx.fillStyle = '#fff';
        ctx.beginPath();
        ctx.arc(W / 2, H / 2, 3.5, 0, Math.PI * 2);
        ctx.fill();

        const boxW = 122, boxH = 230;
        const sixW = 44, sixH = 112;
        ctx.strokeRect(PAD, (H - boxH) / 2, boxW, boxH);
        ctx.strokeRect(W - PAD - boxW, (H - boxH) / 2, boxW, boxH);
        ctx.strokeRect(PAD, (H - sixH) / 2, sixW, sixH);
        ctx.strokeRect(W - PAD - sixW, (H - sixH) / 2, sixW, sixH);

        ctx.strokeStyle = 'rgba(255, 255, 255, 0.9)';
        ctx.lineWidth = 3;
        ctx.strokeRect(PAD - 14, H / 2 - GOAL_HALF, 14, GOAL_HALF * 2);
        ctx.strokeRect(W - PAD, H / 2 - GOAL_HALF, 14, GOAL_HALF * 2);
    }

    function drawPlayers() {
        const drawList = (list, color, border) => {
            list.forEach((p) => {
                const isGK = p.role === 'GK';
                ctx.save();
                if (p.off) ctx.globalAlpha = 0.25;

                ctx.fillStyle = 'rgba(0,0,0,0.35)';
                ctx.beginPath();
                ctx.ellipse(p.x, p.y + 11, 10, 4, 0, 0, Math.PI * 2);
                ctx.fill();

                if (p === ball.owner) {
                    ctx.strokeStyle = 'rgba(250, 204, 21, 0.9)';
                    ctx.lineWidth = 2.5;
                    ctx.beginPath();
                    ctx.arc(p.x, p.y, 15 + Math.sin(animPhase * 0.2) * 1.2, 0, Math.PI * 2);
                    ctx.stroke();
                }

                ctx.fillStyle = isGK ? '#f59e0b' : color;
                ctx.strokeStyle = border;
                ctx.lineWidth = 2;
                ctx.beginPath();
                ctx.arc(p.x, p.y, 11, 0, Math.PI * 2);
                ctx.fill();
                ctx.stroke();

                // Mũi tên hướng chạy
                const sp = Math.hypot(p.vx, p.vy);
                if (sp > 14) {
                    const ux = p.vx / sp, uy = p.vy / sp;
                    ctx.fillStyle = 'rgba(255,255,255,0.85)';
                    ctx.beginPath();
                    ctx.moveTo(p.x + ux * 15, p.y + uy * 15);
                    ctx.lineTo(p.x + ux * 10 - uy * 3.5, p.y + uy * 10 + ux * 3.5);
                    ctx.lineTo(p.x + ux * 10 + uy * 3.5, p.y + uy * 10 - ux * 3.5);
                    ctx.closePath();
                    ctx.fill();
                }

                ctx.fillStyle = '#fff';
                ctx.font = 'bold 8px Segoe UI';
                ctx.textAlign = 'center';
                ctx.textBaseline = 'middle';
                ctx.fillText((p.position || '').slice(0, 3), p.x, p.y);

                ctx.fillStyle = 'rgba(2, 6, 23, 0.72)';
                ctx.fillRect(p.x - 24, p.y + 13, 48, 12);
                ctx.fillStyle = '#f8fafc';
                ctx.font = '600 9px Segoe UI';
                ctx.fillText(p.label || '', p.x, p.y + 19);

                if (p.red_cards > 0 || p.yellow_cards > 0) {
                    ctx.fillStyle = p.red_cards > 0 ? '#ef4444' : '#facc15';
                    ctx.fillRect(p.x + 8, p.y - 12, 6, 8);
                }
                ctx.restore();
            });
        };
        drawList(homePlayers, '#10b981', '#ecfdf5');
        drawList(awayPlayers, '#f43f5e', '#fff1f2');
    }

    function drawBall() {
        for (let i = 0; i < ball.trail.length; i++) {
            const pt = ball.trail[i];
            ctx.fillStyle = `rgba(255, 255, 255, ${(i / ball.trail.length) * 0.35})`;
            ctx.beginPath();
            ctx.arc(pt.x, pt.y, 3 + (i / ball.trail.length) * 3, 0, Math.PI * 2);
            ctx.fill();
        }
        // Bóng đổ trên mặt cỏ
        ctx.fillStyle = 'rgba(0,0,0,0.3)';
        ctx.beginPath();
        ctx.ellipse(ball.x, ball.y + 3, 6 - ball.z * 0.06, 2.6, 0, 0, Math.PI * 2);
        ctx.fill();

        ctx.fillStyle = '#ffffff';
        ctx.strokeStyle = '#0f172a';
        ctx.lineWidth = 1.6;
        ctx.beginPath();
        ctx.arc(ball.x, ball.y - ball.z, 6.5, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
    }

    function drawParticles() {
        for (let i = particles.length - 1; i >= 0; i--) {
            const pt = particles[i];
            pt.x += pt.vx;
            pt.y += pt.vy;
            pt.life -= 0.025;
            if (pt.life <= 0) {
                particles.splice(i, 1);
                continue;
            }
            ctx.globalAlpha = pt.life;
            ctx.fillStyle = pt.color;
            ctx.beginPath();
            ctx.arc(pt.x, pt.y, 3.2, 0, Math.PI * 2);
            ctx.fill();
            ctx.globalAlpha = 1;
        }
    }

    // ---------------------------------------------------------------- vòng lặp
    function step(dt) {
        simTime += dt;
        animPhase += dt * 60;
        if (phase === 'live') {
            runSeq(dt);
            if (freeze > 0 && !seq) freeze = Math.max(0, freeze - dt);
            if (!seq && freeze <= 0) aiOwner(dt);
        }
        updateBall(dt);
        updatePlayers(dt);
    }

    function loop(ts) {
        if (!ctx) return;
        if (lastTs === null) lastTs = ts;
        const real = Math.min(0.1, (ts - lastTs) / 1000);
        lastTs = ts;

        if (!paused) {
            let dt = real * timeScale;
            while (dt > 1e-4) {
                const h = Math.min(dt, 1 / 30);
                step(h);
                dt -= h;
            }
        }

        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        drawPitch();
        drawPlayers();
        drawBall();
        drawParticles();
        requestAnimationFrame(loop);
    }

    return {
        init,
        syncPlayers,
        setFormation,
        setBallZone,
        setPossession,
        setTimeScale,
        setPaused,
        setPhase,
        triggerEventAnimation,
        showBanner,
        // dùng cho kiểm thử
        _debug: { step, ball, get home() { return homePlayers; }, get away() { return awayPlayers; }, kickoff }
    };
})();
