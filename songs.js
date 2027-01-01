(() => {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const LEVELS = ["A1", "A2", "B1"];
  const OPT_KEY = "dw-songs-opt", DONE_KEY = "dw-songs-v1";
  const load = (k, fb) => { try { return JSON.parse(localStorage.getItem(k)) ?? fb; } catch { return fb; } };
  const opt = Object.assign({ mode: "both", inst: "box", voice: load("dw-stories-opt", {}).voice || "", tempo: 1, music: 0.6,
                              showVi: true, loop: false, autoNext: true, timer: 0, level: "all" }, load(OPT_KEY, {}));
  const saveOpt = () => localStorage.setItem(OPT_KEY, JSON.stringify(opt));
  const done = load(DONE_KEY, {});
  // Danh sách câu phẳng của từng bài: { de, vi, n, v }
  const LIST = SONGS.map((s) => ({ ...s, lines: s.verses.flatMap((v, k) => v.map((l) => ({ ...l, v: k }))) }));
  const beats = (l) => l.n.reduce((t, n) => t + n[1] + n[2], 0);

  // ---------- Danh sách ----------
  function renderList() {
    $("levelTabs").innerHTML = [["all", "Tất cả"], ["kids", "🧒 Thiếu nhi"], ["love", "💕 Tình ca"], ...LEVELS.map((l) => [l, l])].map(([v, t]) =>
      `<button class="tab${opt.level === v ? " active" : ""}" data-v="${v}">${t}</button>`).join("");
    $("levelTabs").querySelectorAll(".tab").forEach((b) => (b.onclick = () => { opt.level = b.dataset.v; saveOpt(); renderList(); }));
    const ok = (s) => opt.level === "all" || (opt.level === "kids" ? s.kids : s.level === opt.level);
    const box = $("songList"); box.innerHTML = "";
    LIST.forEach((s, i) => {
      if (!ok(s)) return;
      const sec = Math.round(s.lines.reduce((t, l) => t + beats(l), 0) * 60 / s.bpm / opt.tempo);
      const el = document.createElement("div");
      el.className = "level story-item";
      el.style.setProperty("--lv", `var(--${s.level})`);
      el.innerHTML = `<h3>${s.emoji} ${esc(s.title)}</h3>
        <div class="desc"><b>${esc(s.title_vi)}</b> · ${s.level} · ${Math.floor(sec / 60)}:${String(sec % 60).padStart(2, "0")}${done[s.id] ? " · ✅ đã nghe" : ""}</div>
        <p class="muted small">${esc(s.summary_vi)}<br>${esc(s.author)}</p>
        <div class="row"><button class="btn primary small">🎤 Nghe hát</button> <button class="btn ghost small">🎵 Tập hát</button></div>`;
      const [sing, practice] = el.querySelectorAll("button");
      sing.onclick = () => { openSong(i); video(true); };
      practice.onclick = () => { openSong(i); play(); };
      box.appendChild(el);
    });
    const okM = (love) => (m) => ["all", m.level].includes(opt.level) || (love && opt.level === "love");
    const cards = (sec, list, data, f) => { $(sec).classList.toggle("hidden", !data.some(f)); $(list).innerHTML = data.filter(f).map(card).join(""); };
    const card = (m) => `<div class="level story-item" style="--lv:var(--${m.level})">
        <h3>${m.emoji} ${esc(m.title)}</h3><div class="desc"><b>${esc(m.artist)}</b> · ${m.level}</div>
        <p class="muted small">${esc(m.vi)}</p>
        <div class="song-video hidden"></div>
        <div class="row"><button class="btn primary small" data-video="${m.video}" data-title="${esc(m.title)}">🎤 Nghe hát</button>
          <a class="btn ghost small" target="_blank" rel="noopener" href="https://www.youtube.com/watch?v=${m.video}">Mở trên YouTube</a></div></div>`;
    cards("loveSec", "loveList", SONGS_LOVE, okM(true));
    cards("modernSec", "modernList", SONGS_MODERN, okM(false));
    $("homeScreen").querySelectorAll("[data-video]").forEach((b) => (b.onclick = () => {
      const open = b.classList.contains("playing");
      closeModern();
      if (open) return;
      const card = b.closest(".story-item"), v = card.querySelector(".song-video");
      v.innerHTML = frame(b.dataset.video, b.dataset.title);
      v.classList.remove("hidden"); card.classList.add("wide"); b.classList.add("playing"); b.textContent = "✖ Đóng video";
      card.scrollIntoView({ block: "nearest" });
    }));
    show("homeScreen");
  }
  const frame = (id, title) => `<iframe src="https://www.youtube-nocookie.com/embed/${id}?autoplay=1&rel=0&cc_lang_pref=de" title="${esc(title)}"
        allow="autoplay; encrypted-media; fullscreen" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe>`;
  // Mỗi lúc chỉ một video bài hiện đại được mở
  function closeModern() {
    $("homeScreen").querySelectorAll(".wide").forEach((c) => {
      c.classList.remove("wide");
      const v = c.querySelector(".song-video"); v.innerHTML = ""; v.classList.add("hidden");
      const b = c.querySelector("[data-video]"); b.classList.remove("playing"); b.textContent = "🎤 Nghe hát";
    });
  }
  function show(name) {
    ["homeScreen", "playerScreen"].forEach((s) => $(s).classList.toggle("hidden", s !== name));
    window.scrollTo(0, 0);
  }

  // ---------- Giọng đọc ----------
  let voices = [];
  const score = (v) => (/natural|neural|online|premium|enhanced/i.test(v.name) ? 6 : 0) + (/google/i.test(v.name) ? 3 : 0) +
    (/katja|amala|seraphina|hedda|anna|petra|marlene|vicki|helena|female/i.test(v.name) ? 2 : 0) + (v.lang === "de-DE" ? 1 : 0);
  function loadVoices() {
    voices = speechSynthesis.getVoices().filter((v) => v.lang.toLowerCase().startsWith("de")).sort((a, b) => score(b) - score(a));
    $("voiceSel").innerHTML = voices.map((v) => `<option value="${esc(v.voiceURI)}">${esc(v.name)}${score(v) >= 6 ? " ★" : ""}</option>`).join("") ||
      "<option>Không có giọng tiếng Đức</option>";
    if (!voices.length) return;
    if (!voices.some((v) => v.voiceURI === opt.voice)) opt.voice = voices[0].voiceURI;
    $("voiceSel").value = opt.voice;
  }
  const hasTTS = "speechSynthesis" in window;
  function speak(text, rate, onend) {
    const u = new SpeechSynthesisUtterance(text);
    u.lang = "de-DE"; u.rate = rate; u.volume = volume();
    const v = voices.find((x) => x.voiceURI === opt.voice); if (v) u.voice = v;
    if (onend) u.onend = u.onerror = onend;
    speechSynthesis.cancel();
    speechSynthesis.speak(u);
  }

  // ---------- Nhạc (WebAudio) ----------
  let ac = null, master = null, bus = null;
  // Mỗi nhạc cụ: các họa âm [bội số, âm lượng], độ tắt dần
  const INST = {
    box: { type: "sine", part: [[1, 1], [2, 0.25], [4, 0.18]], oct: 12, decay: 1.6 },
    piano: { type: "triangle", part: [[1, 1], [2, 0.3], [3, 0.1]], oct: 0, decay: 1.2 },
    flute: { type: "sine", part: [[1, 1], [2, 0.18], [3, 0.05]], oct: 12, decay: 0 },
  };
  function initAudio() {
    if (!ac) {
      ac = new (window.AudioContext || window.webkitAudioContext)();
      master = ac.createGain();
      // Tiếng vang nhẹ cho êm
      const d = ac.createDelay(1), fb = ac.createGain(), wet = ac.createGain();
      d.delayTime.value = 0.23; fb.gain.value = 0.3; wet.gain.value = 0.25;
      master.connect(ac.destination); master.connect(d); d.connect(fb).connect(d); d.connect(wet).connect(ac.destination);
    }
    ac.resume();
    setLevel();
  }
  function setLevel() { if (master) master.gain.setTargetAtTime(opt.music * 0.5 * volume(), ac.currentTime, 0.1); }
  function tone(midi, t, dur, amp) {
    const I = INST[opt.inst] || INST.box, f = 440 * 2 ** ((midi + I.oct - 69) / 12);
    const g = ac.createGain(), end = I.decay ? t + Math.max(dur, 0.25) + I.decay : t + dur;
    g.gain.setValueAtTime(0, t);
    if (I.decay) { g.gain.linearRampToValueAtTime(amp, t + 0.01); g.gain.exponentialRampToValueAtTime(0.001, end); }
    else { g.gain.linearRampToValueAtTime(amp * 0.6, t + 0.06); g.gain.setValueAtTime(amp * 0.6, Math.max(t + 0.06, end - 0.07)); g.gain.linearRampToValueAtTime(0, end); }
    g.connect(bus);
    for (const [k, a] of I.part) {
      const o = ac.createOscillator(), og = ac.createGain();
      o.type = I.type; o.frequency.value = f * k; og.gain.value = a;
      o.connect(og).connect(g); o.start(t); o.stop(end + 0.05);
    }
  }

  // ---------- Phát ----------
  const P = { song: 0, idx: 0, playing: false, token: 0, timerEnd: 0, sleep: false };
  const song = () => LIST[P.song];
  let timers = [];
  const later = (fn, ms) => { const my = P.token; timers.push(setTimeout(() => { if (my === P.token && P.playing) fn(); }, Math.max(0, ms))); };

  // Ngắt mọi nốt / giọng đang phát
  function cut() {
    P.token++;
    timers.forEach(clearTimeout); timers = [];
    if (hasTTS) speechSynthesis.cancel();
    if (bus) { const b = bus; b.gain.setTargetAtTime(0, ac.currentTime, 0.03); setTimeout(() => b.disconnect(), 300); bus = null; }
    $("songText").querySelectorAll(".syl.on").forEach((x) => x.classList.remove("on"));
  }
  function start() {
    cut();
    if (opt.mode === "voice") return voiceLine();
    bus = ac.createGain(); bus.connect(master);
    musicLine(ac.currentTime + 0.12);
  }
  // Phát một câu nhạc bắt đầu ở thời điểm t0; câu sau được lên lịch sớm để không bị ngắt quãng
  function musicLine(t0) {
    const s = song(), l = s.lines[P.idx];
    timers = [];
    const spb = 60 / s.bpm / opt.tempo, ms = (t) => (t - ac.currentTime) * 1000;
    const my = P.token, idx = P.idx;
    let t = t0, k = -1;
    for (const [midi, d, rest, txt] of l.n) {
      tone(midi, t, d * spb, 0.5);
      if (opt.inst !== "flute") tone(midi - 12, t, d * spb, 0.13);
      if (txt !== null) { const kk = ++k; later(() => light(idx, kk), ms(t)); }
      t += (d + rest) * spb;
    }
    later(() => {
      mark();
      if (opt.mode === "both" && hasTTS) {
        const fit = l.de.length * 0.07 / ((t - t0) || 1);      // đọc vừa khít độ dài câu nhạc
        speak(l.de, Math.max(0.8, Math.min(1.3, fit)));
      }
    }, ms(t0));
    const last = P.idx + 1 >= s.lines.length;
    const pause = !last && s.lines[P.idx + 1].v !== l.v ? 2 * spb : 0;   // nghỉ ngắn giữa hai lời
    later(() => {
      if (my !== P.token) return;
      if (timeUp()) return;
      if (last) return later(finish, ms(t) + 900);
      P.idx++; musicLine(t + pause);
    }, ms(t) - 250);
  }
  function voiceLine() {
    const l = song().lines[P.idx]; mark();
    const my = P.token;
    let once = false;
    const go = () => {
      if (once || my !== P.token || !P.playing) return;
      once = true;
      if (timeUp()) return;
      if (P.idx + 1 >= song().lines.length) return later(finish, 700);
      P.idx++; later(voiceLine, 300);
    };
    if (!hasTTS) return stop();
    speak(l.de, 0.95 * opt.tempo, go);
    later(go, 5000 + l.de.length * 160 / opt.tempo);   // phòng khi trình duyệt không báo đọc xong
  }
  function finish() {
    const s = song();
    done[s.id] = true; localStorage.setItem(DONE_KEY, JSON.stringify(done));
    if (opt.loop) { P.idx = 0; return start(); }
    if (opt.autoNext || P.sleep) { openSong((P.song + 1) % LIST.length, true); return start(); }
    P.idx = 0; stop();
  }
  // Video người hát thật (nhúng YouTube); mở video thì dừng nhạc của web và ngược lại
  function video(on) {
    const box = $("videoBox");
    if (on) {
      stop();
      box.innerHTML = `${frame(song().video, song().title)}
        <p class="muted small">Lời và nghĩa ở bên dưới; video có thể hát thêm hoặc khác vài câu. Không xem được? <a target="_blank" rel="noopener" href="https://www.youtube.com/watch?v=${song().video}">Mở trên YouTube</a></p>`;
      done[song().id] = true; localStorage.setItem(DONE_KEY, JSON.stringify(done));
    } else box.innerHTML = "";
    box.classList.toggle("hidden", !on);
    $("videoBtn").textContent = on ? "✖ Đóng video" : "🎤 Nghe hát thật";
  }
  function play() { video(false); initAudio(); P.playing = true; if (!P.timerEnd) startTimer(); lockScreen(true); start(); mark(); }
  function stop() { P.playing = false; cut(); P.timerEnd = 0; lockScreen(false); mark(); showTimer(); }
  const toggle = () => (P.playing ? stop() : play());

  function openSong(i, keep) {
    if (!keep) stop();
    video(false); closeModern();
    P.song = i; P.idx = 0;
    const s = song();
    document.documentElement.style.setProperty("--lv", `var(--${s.level})`);
    $("songBadge").textContent = `${s.level} · ${s.emoji}`;
    $("songTitle").textContent = `${s.title} – ${s.title_vi}`;
    $("songSummary").textContent = `${s.summary_vi} (${s.author})`;
    let v = -1;
    $("songText").innerHTML = s.lines.map((l, k) => {
      const head = l.v !== v && s.verses.length > 1 ? `<div class="verse-h">Lời ${l.v + 1}</div>` : ""; v = l.v;
      const de = l.n.filter((n) => n[3] !== null).map((n) => `<span class="syl">${esc(n[3])}</span>${n[4] ? " " : ""}`).join("");
      return `${head}<p class="st-line" data-k="${k}"><span class="st-de">${de}</span><span class="st-vi">${esc(l.vi)}</span></p>`;
    }).join("");
    $("songText").querySelectorAll(".st-line").forEach((p) => (p.onclick = () => { P.idx = +p.dataset.k; play(); }));
    $("glossary").innerHTML = s.glossary.map((g) => `<span class="gl"><b>${esc(g.de)}</b> – ${esc(g.vi)}</span>`).join("");
    $("songText").classList.toggle("show-vi", opt.showVi);
    mark();
    show("playerScreen");
  }
  function light(line, k) {
    $("songText").querySelectorAll(".syl.on").forEach((x) => x.classList.remove("on"));
    $("songText").querySelector(`.st-line[data-k="${line}"]`)?.querySelectorAll(".syl")[k]?.classList.add("on");
  }
  let lastCur = -1;
  function mark() {
    const s = song(), l = s.lines[P.idx];
    $("songText").querySelectorAll(".st-line").forEach((p) => p.classList.toggle("cur", +p.dataset.k === P.idx));
    $("songCount").textContent = `${P.idx + 1}/${s.lines.length}`;
    $("songBar").style.width = `${(P.idx / s.lines.length) * 100}%`;
    if (P.playing && !P.sleep && lastCur !== P.idx) $("songText").querySelector(".st-line.cur")?.scrollIntoView({ block: "center", behavior: "smooth" });
    lastCur = P.idx;
    $("sleepLine").textContent = l.de;
    $("sleepVi").textContent = opt.showVi ? l.vi : "";
    $("playBtn").textContent = P.playing ? "⏸ Tạm dừng" : "▶ Nghe";
  }

  // ---------- Hẹn giờ & chế độ ngủ ----------
  function volume() {   // nhỏ dần trong 3 phút cuối
    return P.timerEnd ? Math.max(0.1, Math.min(1, (P.timerEnd - Date.now()) / 180000)) : 1;
  }
  function startTimer() { P.timerEnd = opt.timer ? Date.now() + opt.timer * 60000 : 0; showTimer(); }
  function timeUp() {
    if (!P.timerEnd || Date.now() < P.timerEnd) return false;
    stop(); $("sleepInfo").textContent = "Đã tắt. Chúc ngủ ngon!";
    return true;
  }
  function showTimer() {
    const left = P.timerEnd ? Math.max(0, Math.round((P.timerEnd - Date.now()) / 1000)) : 0;
    const t = left ? `Tắt sau ${Math.floor(left / 60)}:${String(left % 60).padStart(2, "0")}` : "";
    $("timerLeft").textContent = t;
    if (t) $("sleepInfo").textContent = t;
  }
  setInterval(() => { if (P.playing) { showTimer(); setLevel(); timeUp(); } }, 1000);
  let wake = null;
  async function lockScreen(on) {
    try {
      if (on && P.sleep && "wakeLock" in navigator && !wake) wake = await navigator.wakeLock.request("screen");
      if (!on && wake) { await wake.release(); wake = null; }
    } catch { wake = null; }
  }
  function sleepMode(on) {
    P.sleep = on;
    $("sleepOverlay").classList.toggle("hidden", !on);
    if (on) {
      $("sleepInfo").textContent = "";
      if (!opt.timer) { opt.timer = 30; $("sleepTimer").value = "30"; saveOpt(); }
      if (!P.playing) play(); else { startTimer(); lockScreen(true); }
      document.documentElement.requestFullscreen?.().catch(() => {});
    } else {
      if (wake) { wake.release().catch(() => {}); wake = null; }
      if (document.fullscreenElement) document.exitFullscreen?.().catch(() => {});
    }
    mark();
  }

  // ---------- Điều khiển ----------
  const restart = () => { if (P.playing) start(); };
  const sel = (id, after) => { $(id).value = opt[id]; $(id).onchange = (e) => { opt[id] = e.target.value; saveOpt(); after && after(); }; };
  sel("mode", restart); sel("inst", restart);
  $("voiceSel").onchange = (e) => { opt.voice = e.target.value; saveOpt(); };
  $("tempo").value = opt.tempo; $("tempoVal").textContent = opt.tempo.toFixed(2) + "×";
  $("tempo").oninput = (e) => { opt.tempo = +e.target.value; $("tempoVal").textContent = opt.tempo.toFixed(2) + "×"; saveOpt(); };
  $("tempo").onchange = restart;
  $("music").value = opt.music;
  $("music").oninput = (e) => { opt.music = +e.target.value; saveOpt(); setLevel(); };
  const chk = (id, after) => { $(id).checked = opt[id]; $(id).onchange = (e) => { opt[id] = e.target.checked; saveOpt(); after && after(); }; };
  chk("showVi", () => { $("songText").classList.toggle("show-vi", opt.showVi); mark(); });
  chk("loop"); chk("autoNext");
  $("sleepTimer").value = String(opt.timer);
  $("sleepTimer").onchange = (e) => { opt.timer = +e.target.value; saveOpt(); if (P.playing) startTimer(); };
  $("playBtn").onclick = toggle;
  const jump = (d) => { P.idx = Math.max(0, Math.min(song().lines.length - 1, P.idx + d)); P.playing ? start() : mark(); };
  $("prevBtn").onclick = () => jump(-1);
  $("nextBtn").onclick = () => jump(1);
  $("sleepBtn").onclick = () => sleepMode(true);
  $("sleepOverlay").onclick = () => sleepMode(false);
  $("videoBtn").onclick = () => video($("videoBox").classList.contains("hidden"));
  $("backBtn").onclick = () => { stop(); video(false); renderList(); };
  document.addEventListener("keydown", (e) => {
    if ($("playerScreen").classList.contains("hidden") || /INPUT|SELECT/.test(document.activeElement.tagName)) return;
    if (e.key === " ") { e.preventDefault(); toggle(); }
    if (e.key === "Escape" && P.sleep) sleepMode(false);
    if (e.key === "ArrowRight") jump(1);
    if (e.key === "ArrowLeft") jump(-1);
  });

  if (hasTTS) { loadVoices(); speechSynthesis.onvoiceschanged = loadVoices; }
  window.__songs = { P, opt, LIST };   // để kiểm thử
  renderList();
})();
