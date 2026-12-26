(() => {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const { profile, clips, data, channels, ranges, geo } = JSON.parse($("session").textContent);
  const initial = clips.map((item) => JSON.stringify(item)),
    drafts = new Map();
  const handLabel = (name) =>
    ({ open: "paume", offer: "offrande", fist: "poing", back: "dos" })[name] || name;
  const labels = {
    sway: "Buste · décalage",
    rise: "Buste · élévation",
    lean: "Buste · inclinaison",
    twist: "Buste · profondeur",
    hips: "Bassin · appui",
    bend: "Bassin · flexion",
    lift: "Épaule",
    arm: "Bras",
    fore: "Avant-bras",
    curl: "Raccourci",
    turn: "Présentation de main",
    wrist: "Poignet",
    knee: "Genou",
    tip: "Talon",
    step: "Pas",
    travel: "Déplacement du pied",
  };
  const copy = (obj) => JSON.parse(JSON.stringify(obj)),
    ns = ["R", "L"],
    zero = new Float32Array(0);
  const ids = geo.map((m) => profile.prefix + m.n),
    stack = geo.map((m) => m.z);
  const core = {
    getModel: () => ({ drawables: { ids } }),
    getDrawableVertices: (i) => geo[i].v || zero,
    getDrawableVertexUvs: (i) => geo[i].v || zero,
    getDrawableVertexIndices: (i) => geo[i].tri || [],
    getDrawableVertexIndexCount: (i) => geo[i].tri?.length || 0,
    getDrawableVertexCount: (i) => (geo[i].v?.length || 0) / 2,
    getDrawableOpacity: (i) => geo[i].o,
    getDrawableDynamicFlagIsVisible: (i) => geo[i].o > 0.001,
    getDrawableRenderOrders: () => stack,
    getDrawableTextureIndices: () => 0,
  };
  const rig = ArticulatedMotion.attach(core, data, 1);
  let clip,
    undo = [],
    playing = false,
    last = 0,
    ms = 0;
  const [width, height, ox, oy, pixels] = profile.canvas,
    unit = profile.unit;
  const report = (msg, error = false) => {
    $("status").textContent = msg;
    $("status").classList.toggle("error", error);
  };
  const button = (name, fn) => {
    const a = document.createElement("button");
    a.textContent = name;
    a.onclick = fn;
    return a;
  };
  for (const [i, c] of clips.entries()) $("source").add(new Option(c.title || c.id, i));
  for (const k of channels) {
    const suffix = k.split(".").pop(),
      prefix = k.includes(".") ? (k[0] === "R" ? "Droite · " : "Gauche · ") : "";
    $("channel").add(new Option(prefix + labels[suffix], k));
  }
  for (const s of ns) {
    $(s).add(new Option("Repos", ""));
    for (const n of Object.keys(profile.hands)) $(s).add(new Option(handLabel(n), n));
  }
  const key = () => $("channel").value;
  const line = () => clip.tracks[key()] || [];
  const range = () => ranges[key().split(".").pop()];
  // Match motion.py while editing. A through-key is not a request to stop.
  function tangent(keys, i) {
    if (!i || i === keys.length - 1) return 0;
    const [x, a] = keys[i - 1], [y, b] = keys[i], [z, c] = keys[i + 1];
    const h = y - x, k = z - y, prev = (b - a) / h, next = (c - b) / k;
    return prev * next <= 0 ? 0 : (3 * (h + k)) / ((h + 2 * k) / prev + (2 * h + k) / next);
  }
  function at(track, t, source = clip) {
    const keys = [[0, 0], ...track, [source.duration, 0]];
    for (let i = 1; i < keys.length; i++) {
      const [a, v] = keys[i - 1], [b, z] = keys[i];
      if (t <= b) {
        const u = (t - a) / (b - a);
        const base = v + (z - v) * u * u * (3 - 2 * u);
        if (source.interpolation !== "flow") return base;
        const slopes = (1 - u) * tangent(keys, i - 1) - u * tangent(keys, i);
        return base + u * (1 - u) * (b - a) * slopes;
      }
    }
    return 0;
  }
  function validate(c) {
    if (
      (c.interpolation !== undefined && !["ease", "flow"].includes(c.interpolation)) ||
      !/^[a-z][a-z0-9_]{0,40}$/.test(c.id) ||
      !Number.isInteger(c.duration) ||
      c.duration < 320 ||
      c.duration > 15000 ||
      !(c.accent > 0 && c.accent < c.duration) ||
      (c.hold != null && !(c.hold >= c.accent && c.hold < c.duration))
    )
      throw Error("Identifiant ou temps incorrect");
    for (const [k, keys] of Object.entries(c.tracks)) {
      if (!channels.includes(k) || !Array.isArray(keys) || !keys.length) throw Error("Axe invalide");
      const [a, b] = ranges[k.split(".").pop()];
      let prev = 0;
      for (const [t, v] of keys) {
        if (!(Number.isFinite(t) && prev < t && t < c.duration && Number.isFinite(v) && v >= a && v <= b))
          throw Error("Clé invalide · " + k);
        prev = t;
      }
    }
    for (const [s, h] of Object.entries(c.hands))
      if (!ns.includes(s) || !Object.hasOwn(profile.hands, h)) throw Error("Main inconnue");
    for (const s of ns)
      if (!!c.hands[s] !== !!c.tracks[s + ".turn"]) throw Error("Associe la main à sa présentation");
    for (const g of c.contacts || [])
      if (
        !ns.includes(g.side) ||
        ![-1, 1].includes(g.branch) ||
        !(g.ramp > 0 && g.ramp <= g.start && g.start <= g.stop && g.stop + g.ramp <= c.duration) ||
        !Array.isArray(g.target) ||
        g.target.length !== 2 ||
        !g.target.every(Number.isFinite)
      )
        throw Error("Contact incorrect");
  }
  function anchors(goal) {
    const obj = geo.find((e) => e.n === goal.mesh);
    if (!obj?.v) throw Error("Cible absente du profil · " + goal.mesh);
    const pt = (i) => [ox + pixels * obj.v[2 * i], oy - pixels * obj.v[2 * i + 1]];
    const area = (a, b, c) => (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]);
    return [goal.target, [2 * profile.root[0] - goal.target[0], goal.target[1]]].map((p) => {
      for (let i = 0; i < obj.tri.length; i += 3) {
        const f = obj.tri.slice(i, i + 3),
          [a, b, c] = f.map(pt),
          d = area(a, b, c);
        if (Math.abs(d) < 1e-7) continue;
        const u = area(p, b, c) / d,
          v = area(p, c, a) / d;
        if (Math.min(u, v, 1 - u - v) >= -1e-5) return [...f, u, v];
      }
      throw Error("Cible hors maillage");
    });
  }
  function preview(c) {
    validate(c);
    // Exact exported tracks for unedited clips. For edits, animate the new keys
    // using the same joint player and recompute live contact anchors.
    if (initial.includes(JSON.stringify(c)) && Object.hasOwn(data.clips, c.id)) return data.clips[c.id];
    const frames = Math.round(c.duration * 0.04) + 1,
      tracks = {};
    for (const [k, keys] of Object.entries(c.tracks)) {
      tracks[k] = Array.from({ length: frames }, (_, i) =>
        at(keys, (i * c.duration) / (frames - 1), c)
      );
    }
    const contacts = (c.contacts || []).map((g) => ({ ...g, anchors: anchors(g) }));
    return { ...c, frames, tracks, contacts };
  }
  function update(c, t, reset = false) {
    try {
      const motion = preview(c);
      if (reset) undo = [];
      else {
        undo.push(clip);
        if (undo.length > 64) undo.shift();
      }
      clip = c;
      data.clips.__draft = motion;
      playing = false;
      $("play").textContent = "Lecture";
      $("time").max = clip.duration;
      $("beat").value = clip.accent;
      $("interpolation").value = clip.interpolation ?? "ease";
      $("duration").value = clip.duration;
      $("hold").value = clip.hold || 0;
      $("name").value = clip.id;
      $("title").value = clip.title || "";
      for (const s of ns) $(s).value = clip.hands[s] || "";
      $("goals").replaceChildren();
      for (const [index, g] of (clip.contacts || []).entries()) {
        const row = document.createElement("div");
        row.className = "group";
        row.textContent = g.mesh || "Cible";
        for (let i = 0; i < 2; i++) {
          const input = document.createElement("input");
          input.type = "number";
          input.value = g.target[i];
          input.ariaLabel = "Cible " + (i ? "Y" : "X");
          input.onchange = () => {
            const c = copy(clip);
            c.contacts[index].target[i] = +input.value;
            update(c, ms);
          };
          row.append(input);
        }
        $("goals").append(row);
      }
      drafts.set($("source").value, clip);
      report(reset ? "Prêt" : "Aperçu modifié · exporte pour conserver le geste");
      seek(t);
      return true;
    } catch (e) {
      report(e.message, true);
      return false;
    }
  }
  function seek(t) {
    ms = Math.max(0, Math.min(clip.duration, Math.round(t)));
    $("time").value = ms;
    $("clock").textContent = ms + " ms";
    const [a, b] = range(),
      v = at(line(), ms);
    for (const field of [$("number"), $("value")]) {
      field.min = a;
      field.max = b;
      field.step = b - a < 2 ? 0.001 : 0.01;
      field.value = v.toFixed(3);
    }
    $("unit").textContent = "[" + a + " … " + b + "]";
    $("track").replaceChildren();
    for (const [t] of line()) {
      const el = button(t, () => seek(t));
      el.classList.toggle("here", t === ms);
      $("track").append(el);
    }
    $("drop").disabled = !line().some(([t]) => t === ms);
    $("add").disabled = ms === 0 || ms === clip.duration;
    $("undo").disabled = !undo.length;
    render();
  }

  function canvas(id) {
    const el = $(id),
      q = el.getContext("2d"),
      w = el.clientWidth,
      h = el.clientHeight;
    if (el.width !== w * 2 || el.height !== h * 2) {
      el.width = w * 2;
      el.height = h * 2;
    }
    q.setTransform(2, 0, 0, 2, 0, 0);
    q.clearRect(0, 0, w, h);
    q.lineCap = q.lineJoin = "round";
    function line(a, b, color, weight = 1) {
      q.beginPath();
      q.moveTo(...a);
      q.lineTo(...b);
      q.strokeStyle = color;
      q.lineWidth = weight;
      q.stroke();
    }
    function dot(a, color, r = 4) {
      q.beginPath();
      q.arc(...a, r, 0, Math.PI * 2);
      q.fillStyle = color;
      q.fill();
    }
    return { w, h, q, line, dot };
  }
  function render() {
    const figure = canvas("figure"),
      curve = canvas("curve");
    const { w, h, q, dot, line: link } = figure;
    const sc = Math.min((w - 26) / width, (h - 42) / height);
    q.translate((w - width * sc) / 2, 20);
    q.scale(sc, sc);
    const teal = "#73dcc1",
      gold = "#e8b26a",
      neutral = "#c0d8d2",
      u = unit / 100;
    for (let i = 0; i < height; i += unit / 4) link([0, i], [width, i], "#204046", 1 / sc);
    link([width / 2, 0], [width / 2, height], "#38575a", 1 / sc);
    const time = Math.min(ms, clip.duration - 0.001);
    rig.player.stop(0, true);
    rig.player.start("__draft", $("mirror").checked ? "left" : "right", 0);
    rig.step(time, false, $("tight").checked);
    core.getDrawableRenderOrders();
    const A = rig.arms,
      body = (x, y) => rig.project(x, y);
    const hip = body(...profile.root);
    const neck = body(profile.root[0], profile.yoke);
    const face = body(profile.root[0], profile.yoke - 47 * u);
    const shoulder = (s) => [A[s].x, A[s].y];
    link(hip, neck, "#264f53", 50 * u);
    link(shoulder("L"), shoulder("R"), neutral, u * 3);
    link(hip, neck, neutral, u * 3);
    link(neck, face, neutral, 5 * u);
    dot(face, "#285356", 35 * u);
    dot(face, "#102e32", 32 * u);
    for (const sign of [-1, 1])
      dot(body(profile.root[0] + sign * 12 * u, profile.yoke - 45 * u), neutral, 2.4 * u);
    dot(hip, neutral, 5 * u);
    for (const s of ns) {
      const leg = profile.legs[s],
        a = A[s],
        color = s === "R" ? gold : teal;
      const knee = rig.project(...leg.knee, "leg" + s),
        ankle = rig.project(...leg.ankle, "foot" + s),
        toe = rig.project(...leg.toe, "foot" + s);
      const thigh = body(leg.knee[0], profile.root[1]);
      link(hip, thigh, neutral, 3 * u);
      dot(thigh, neutral, 4 * u);
      const arm = [shoulder(s), [a.elbowX, a.elbowY], [a.wristX, a.wristY]];
      for (const path of [arm, [thigh, knee, ankle, toe]]) {
        for (let i = 1; i < path.length; i++) {
          link(path[i - 1], path[i], color + "44", 16 * u);
          link(path[i - 1], path[i], color, 2 * u);
        }
        for (const pt of path) {
          dot(pt, color, 4.7 * u);
          dot(pt, "#102e32", 2.4 * u);
        }
      }
      const wrist = arm[2],
        fingers = [wrist[0] + Math.sin(a.angle) * 21 * u, wrist[1] - Math.cos(a.angle) * 21 * u];
      link(wrist, fingers, color, 7 * u);
      if (a.replace) {
        dot(fingers, color, 10 * u);
        q.font = 11 / sc + "px system-ui";
        q.fillStyle = "#eff5ed";
        q.fillText(handLabel(rig.player.hands[s]), fingers[0] + 14 * u, fingers[1]);
      }
      const t = leg.toe;
      link([t[0] - 13 * u, t[1] + 6 * u], [t[0] + 13 * u, t[1] + 6 * u], neutral, 1.3 * u);
    }
    const [a, b] = range(),
      v = (t, n) => [8 + (t * (curve.w - 16)) / clip.duration, 8 + ((b - n) * (curve.h - 16)) / (b - a)];
    curve.line(v(0, 0), v(clip.duration, 0), "#cbdbd3");
    curve.line(v(ms, a), v(ms, b), "#be8731");
    let last = v(0, 0);
    for (let i = 1; i <= 180; i++) {
      const t = (i * clip.duration) / 180,
        pt = v(t, at(line(), t));
      curve.line(last, pt, "#127768", 2);
      last = pt;
    }
    for (const [t, n] of line()) curve.dot(v(t, n), ms === t ? "#e99e33" : "#13584c", 4);
  }
  function edit(remove = false) {
    const name = key(),
      c = copy(clip),
      keys = line().filter(([t]) => t !== ms);
    if (!remove) keys.push([ms, +$("number").value]);
    if (keys.length) c.tracks[name] = keys.sort((a, b) => a[0] - b[0]);
    else delete c.tracks[name];
    update(c, ms);
  }
  function choose() {
    const c = drafts.get($("source").value) || clips[+$("source").value];
    $("channel").value = Object.keys(c.tracks).find((k) => k.endsWith(".arm")) || Object.keys(c.tracks)[0];
    update(copy(c), c.accent, true);
  }
  $("play").onclick = () => {
    playing = !playing;
    if (playing && ms >= clip.duration) seek(0);
    last = performance.now();
    $("play").textContent = playing ? "Pause" : "Lecture";
  };
  function animate(now) {
    if (playing) {
      seek(ms + (now - last) * Number($("speed").value));
      if (ms >= clip.duration) $("play").click();
    }
    last = now;
    requestAnimationFrame(animate);
  }
  $("add").onclick = () => edit();
  $("drop").onclick = () => edit(true);
  $("undo").onclick = () => {
    if (!undo.length) return;
    const stack = undo.slice(0, -1);
    update(undo.at(-1), ms, true);
    undo = stack;
    $("undo").disabled = !stack.length;
  };
  $("value").oninput = () => ($("number").value = $("value").value);
  $("number").oninput = () => ($("value").value = $("number").value);
  $("time").oninput = () => seek(+$("time").value);
  $("curve").onpointerdown = (e) => seek(((e.offsetX - 8) / ($("curve").clientWidth - 16)) * clip.duration);
  $("channel").onchange = () => seek(ms);
  $("source").onchange = choose;
  $("accent").onclick = () => seek(clip.accent);
  $("tight").onchange = $("mirror").onchange = render;
  $("duration").onchange = () => {
    const c = copy(clip),
      duration = +$("duration").value,
      scale = duration / clip.duration;
    const time = (t) => Math.round(t * scale);
    c.duration = duration;
    c.accent = time(c.accent);
    if (c.hold) c.hold = time(c.hold);
    for (const keys of Object.values(c.tracks)) for (const point of keys) point[0] = time(point[0]);
    for (const g of c.contacts || [])
      for (const field of ["start", "stop", "ramp"]) g[field] = time(g[field]);
    update(c, time(ms));
  };
  $("interpolation").onchange = () => {
    const c = copy(clip);
    c.interpolation = $("interpolation").value;
    update(c, ms);
  };
  $("beat").onchange =
    $("hold").onchange =
    $("name").onchange =
    $("title").onchange =
      () => {
        const c = copy(clip);
        c.id = $("name").value;
        c.title = $("title").value;
        c.accent = +$("beat").value;
        if (+$("hold").value) c.hold = +$("hold").value;
        else delete c.hold;
        update(c, ms);
      };
  for (const side of ns)
    $(side).onchange = () => {
      const c = copy(clip),
        hand = $(side).value,
        k = side + ".turn";
      if (hand) {
        c.hands[side] = hand;
        c.tracks[k] ??= [
          [Math.max(1, Math.round(c.accent * 0.65)), 1],
          [Math.round((c.accent + c.duration) / 2), 1],
        ];
      } else {
        delete c.hands[side];
        delete c.tracks[k];
      }
      update(c, ms);
    };
  $("save").onclick = () => {
    const objectURL = URL.createObjectURL(
      new Blob([JSON.stringify(clip, null, 2) + "\n"], { type: "application/json" })
    );
    const a = document.createElement("a");
    a.download = clip.id + ".json";
    a.href = objectURL;
    a.click();
    setTimeout(() => URL.revokeObjectURL(objectURL), 2000);
    report("Courbes sources exportées · les options de lecture restent locales");
  };
  $("import").onchange = async () => {
    try {
      const c = JSON.parse(await $("import").files[0].text());
      validate(c);
      preview(c);
      $("source").add(new Option((c.title || c.id) + " · import", clips.length));
      clips.push(c);
      $("source").value = clips.length - 1;
      choose();
    } catch (e) {
      report(e.message, true);
    }
    $("import").value = "";
  };
  window.addEventListener("resize", render);
  choose();
  requestAnimationFrame(animate);
})();
