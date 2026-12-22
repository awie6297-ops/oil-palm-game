/* ===== 小小油棕园主 · 背景音乐和音效（2026-12-22）=====
   音乐全部自己写、自己做的，没有用别人的歌。只管声音，不碰存档。
   音乐开关存在每部手机自己的 opg_music（不会上云）；音效开关沿用游戏原来的 🔊。 */
(function () {
  'use strict';
  var POS = {"tap": [0.402, 0.09], "open": [0.612, 0.35], "chop0": [1.082, 0.36], "chop1": [1.562, 0.36], "chop2": [2.042, 0.36], "fall0": [2.522, 0.42], "fall1": [3.062, 0.42], "fall2": [3.602, 0.42], "plop0": [4.142, 0.42], "plop1": [4.682, 0.42], "plop2": [5.222, 0.42], "fert0": [5.762, 0.34], "fert1": [6.222, 0.34], "fert2": [6.682, 0.34], "weed0": [7.142, 0.5], "weed1": [7.762, 0.5], "weed2": [8.382, 0.5], "lorry": [9.002, 1.9], "dozer0": [11.022, 0.75], "dig0": [11.892, 0.5], "dozer1": [12.512, 0.75], "dig1": [13.382, 0.5], "horn": [14.002, 0.62], "coin": [14.742, 0.5], "cash": [15.362, 1.1], "scale": [16.582, 1.0], "win": [17.702, 1.5], "big": [19.322, 2.9], "right": [22.342, 1.1], "oops": [23.562, 0.75], "talk0": [24.432, 0.16], "talk1": [24.712, 0.16], "talk2": [24.992, 0.16], "month": [25.272, 1.3], "mud": [26.692, 0.9], "house": [27.712, 1.2], "buy": [29.032, 0.9], "siren": [30.052, 0.85], "bird0": [31.022, 1.0], "bird1": [32.142, 1.0], "bird2": [33.262, 1.0], "thunder": [34.382, 2.6], "drone": [37.102, 1.0]};
  var LEN = {"title": 38.4, "farm1": 44.651156462585035, "farm2": 38.57142857142857, "rain": 41.142857142857146, "market": 48.0, "story": 38.91891156462585, "finale": 35.55555555555556};
  var LISTS = { farm: ['farm1', 'farm2'] };                       // 一首放两遍就换一首，不会听到腻
  var GAIN = { title: 0.30, farm1: 0.30, farm2: 0.30, rain: 0.34, market: 0.27, story: 0.30, finale: 0.36 };
  var VARS = {}, RAIN_LEN = 8, RAIN_GAIN = 0.05;
  var MUSIC_VOL = 0.5, SFX_VOL = 0.6;                              // 2026-12-22 四眼仔：不要太大声。要调大小只改这两个数字
  Object.keys(POS).forEach(function (k) { var m = /^([a-z]+)(\d)$/.exec(k); if (m) (VARS[m[1]] = VARS[m[1]] || []).push(k); });

  var ctx = null, master, sfxBus, musBus, duckBus, ambBus, comp;
  var buf = {}, loading = {}, sfxBase = 0, lastVar = {}, lastAt = {};
  var scene = null, track = null, cur = null, duck = 1, rainOn = false, rainNode = null, lastPlay = -9, order = [];
  var musicOn = (function () { try { return localStorage.getItem('opg_music') !== '0'; } catch (e) { return true; } })();

  var early = null;                                                // 一打开就先下载音效，第一下就有声音
  function bytes(name) {
    if (name === 'sfx' && early) { var e = early; early = null; return e; }
    return fetch('snd/' + name + '.mp3').then(function (r) { if (!r.ok) throw new Error(r.status); return r.arrayBuffer(); });
  }
  function load(name) {
    if (buf[name]) return Promise.resolve(buf[name]);
    if (loading[name]) return loading[name];
    return loading[name] = bytes(name).then(function (ab) {
      return new Promise(function (ok, no) { ctx.decodeAudioData(ab, ok, no); });
    }).then(function (b) {
      buf[name] = b; delete loading[name];
      if (name === 'sfx') { var d = b.getChannelData(0), i = 0; while (i < d.length && Math.abs(d[i]) < 0.3) i++; sfxBase = i / b.sampleRate; }   // 每种手机解码会慢一点点，用开头的“嗒”对准
      else if (name !== 'rainfall') { order = order.filter(function (n) { return n !== name; }); order.push(name); while (order.length > 3) { var o = order.shift(); if (o !== track) delete buf[o]; else order.push(o); } }   // 旧手机：最多留 3 首在记忆体
      return b;
    }).catch(function (e) { setTimeout(function () { delete loading[name]; }, 15000); throw e; });
  }
  function gain(v, to) { var g = ctx.createGain(); g.gain.value = v; g.connect(to); return g; }
  function glide(p, v, s) { var t = ctx.currentTime; p.cancelScheduledValues(t); p.setTargetAtTime(v, t, s / 3); }

  function unlock() {
    if (!ctx) {
      try { ctx = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) { return; }
      comp = ctx.createDynamicsCompressor(); comp.threshold.value = -10; comp.ratio.value = 6; comp.attack.value = 0.004; comp.release.value = 0.18; comp.connect(ctx.destination);
      master = gain(1, comp); sfxBus = gain(SFX_VOL, master); duckBus = gain(duck, master); musBus = gain(MUSIC_VOL, duckBus); ambBus = gain(1, duckBus);
      load('sfx').catch(function () {});
      apply();
    }
    if (ctx.state !== 'running' && !document.hidden) { try { var p = ctx.resume(); if (p && p.catch) p.catch(function () {}); } catch (e) {} }
  }

  function play(name, o) {
    o = o || {};
    if (!ctx) return false;
    if (SND.muted()) return true;
    if (!buf.sfx || ctx.state !== 'running') {
      if (o.late || (!loading.sfx && !buf.sfx)) return !!o.late;   // 载不到：游戏用回旧的声音
      var born = performance.now(); load('sfx').then(function () { setTimeout(function () { if (performance.now() - born < 900) { o.late = true; play(name, o); } }, 30); }).catch(function () {});
      return true;
    }
    var k = name, t = ctx.currentTime;
    if (VARS[name]) { var v = VARS[name], n; do { n = Math.floor(Math.random() * v.length); } while (v.length > 1 && n === lastVar[name]); lastVar[name] = n; k = v[n]; }   // 同一个声音不会连续重复
    var p = POS[k]; if (!p) return false;
    if (lastAt[name] && t - lastAt[name] < 0.05) return true;     // 两个工人同时做，只响一次
    lastAt[name] = t; lastPlay = t;
    var s = ctx.createBufferSource(), g = gain(o.vol === undefined ? 0.8 : o.vol, sfxBus);
    s.buffer = buf.sfx; s.playbackRate.value = o.rate || (o.exact ? 1 : 0.97 + Math.random() * 0.06);
    s.connect(g); s.start(t + (o.delay || 0), sfxBase + p[0], p[1] + 0.02);
    s.onended = function () { g.disconnect(); };
    return true;
  }

  function stop(c, s) { if (!c) return; glide(c.g.gain, 0, s); try { c.src.stop(ctx.currentTime + s + 0.6); } catch (e) {} c.src.onended = function () { c.g.disconnect(); }; }
  function start(name, s) {
    track = name;
    load(name).then(function (b) {
      if (track !== name || !wantMusic() || (cur && cur.name === name)) return;
      var old = cur, src = ctx.createBufferSource(), g = gain(0, musBus);
      src.buffer = b; src.loop = true; src.loopStart = 0.2; src.loopEnd = 0.2 + LEN[name];
      src.connect(g); src.start(0, 0.4); glide(g.gain, GAIN[name], s);
      cur = { name: name, src: src, g: g, t: ctx.currentTime }; stop(old, s);
    }).catch(function () { if (track === name) track = null; });
  }
  function wantMusic() { return musicOn && !!scene; }
  function apply() {
    if (!ctx) return;
    if (!wantMusic()) { if (cur) stop(cur, 0.8); cur = null; track = null; return; }
    var l = LISTS[scene] || [scene];
    if (l.indexOf(track) < 0) start(l[Math.floor(Math.random() * l.length)], 1.8);
    else if (l.length > 1 && cur && cur.name === track && ctx.currentTime - cur.t > LEN[track] * 2 - 1.5) start(l[(l.indexOf(track) + 1) % l.length], 3);
  }
  function setRain(on) {
    on = !!on && !SND.muted();
    if (on === rainOn || !ctx) return; rainOn = on;
    if (!on) { if (rainNode) stop(rainNode, 1.5); rainNode = null; return; }
    load('rainfall').then(function (b) {
      if (!rainOn || rainNode) return;
      var s = ctx.createBufferSource(), g = gain(0, ambBus); s.buffer = b; s.loop = true; s.loopStart = 0.2; s.loopEnd = 0.2 + RAIN_LEN;
      s.connect(g); s.start(0, 0.4); glide(g.gain, RAIN_GAIN, 2); rainNode = { src: s, g: g };
    }).catch(function () { rainOn = false; });
  }

  // ---- 伯伯说话（snd/vo/*.mp3）：说话时背景音乐会变小声；关了 🔊 就不说 ----
  var VOICE_VOL = 1.0, voBuf = {}, voOrd = [], vo = null, voId = 0;
  function voLoad(n) {
    voOrd = voOrd.filter(function (x) { return x !== n; }); voOrd.push(n); if (voOrd.length > 12) delete voBuf[voOrd.shift()];   // 只留最近 12 句，不占手机内存
    return voBuf[n] || (voBuf[n] = bytes('vo/' + n).then(function (ab) { return new Promise(function (ok, no) { ctx.decodeAudioData(ab, ok, no); }); }).catch(function (e) { delete voBuf[n]; throw e; }));
  }
  function hush() { voId++; if (!vo) return; var v = vo; vo = null; v.src.onended = null; glide(v.g.gain, 0, 0.15); try { v.src.stop(ctx.currentTime + 0.3); } catch (e) {} }
  function say(n, done) {                                          // done(true) = 说完了；done(false) = 没有声音可以说
    hush(); if (!ctx || SND.muted()) { if (done) done(false); return false; }
    var id = voId;
    voLoad(n).then(function (b) {
      if (id !== voId || SND.muted()) return;
      var s = ctx.createBufferSource(), g = gain(VOICE_VOL, master); s.buffer = b; s.connect(g); s.start(ctx.currentTime + 0.05);
      vo = { src: s, g: g }; s.onended = function () { g.disconnect(); if (id === voId) { vo = null; if (done) done(true); } };
    }).catch(function () { if (id === voId && done) done(false); });
    return true;
  }

  function sayAll(list, done) {                                    // 一句接一句说
    var i = 0; (function next(ok) { if (i >= list.length || ok === false) { if (done) done(ok !== false); return; } say(list[i++], next); })();
    return !!ctx && !SND.muted() && list.length > 0;
  }

  window.addEventListener('load', function () { setTimeout(function () { if (!ctx) { early = bytes('sfx'); early.catch(function () { early = null; }); } }, 1200); });

  var SND = window.OPGSound = {
    muted: function () { return false; },                         // 游戏会换成看 🔊 开关
    unlock: unlock, play: play, rain: setRain, tick: apply,
    scene: function (n) { if (n !== scene) { scene = n; apply(); } },
    duck: function (v) { if (v === duck) return; duck = v; if (ctx) glide(duckBus.gain, v, v < 1 ? 0.35 : 1.2); },
    say: say, sayAll: sayAll, hush: hush, preVoice: function (l) { if (ctx) l.forEach(function (n) { voLoad(n).catch(function () {}); }); }, get talking() { return !!vo; },
    quiet: function (s) { return !ctx || ctx.currentTime - lastPlay > s; },
    get music() { return musicOn; },
    setMusic: function (on) { musicOn = !!on; try { localStorage.setItem('opg_music', musicOn ? '1' : '0'); } catch (e) {} apply(); },
    names: Object.keys(POS), info: function () { return { state: ctx && ctx.state, scene: scene, track: track, playing: cur && cur.name, duck: duck, rain: rainOn, loaded: Object.keys(buf) }; }
  };
  ['pointerdown', 'pointerup', 'keydown', 'click'].forEach(function (e) { window.addEventListener(e, unlock, { capture: true, passive: true }); });   // 手机规定：手指碰过画面才可以出声
  document.addEventListener('visibilitychange', function () {     // 关屏、切去别的 App：马上安静
    if (!ctx) return;
    if (document.hidden) ctx.suspend().catch(function () {}); else ctx.resume().catch(function () {});
  });
})();
