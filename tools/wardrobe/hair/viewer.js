(() => {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const {
    data,
    sources,
    layers,
    spec,
    pages = {},
    inserts = [],
  } = JSON.parse($("project").textContent);
  const original = structuredClone(data.response),
    input = sources.map((a) => Float32Array.from(a));
  const rig = new StrandMotion.Rig(data);
  const ctx = $("overlay").getContext("2d", { willReadFrequently: true });
  const gl = $("mesh").getContext("webgl", { alpha: true, antialias: true, premultipliedAlpha: true });
  const order = layers.map((l, i) => i).sort((a, b) => layers[a][1] - layers[b][1]);
  const atlas = new Map(),
    slots = [];
  const drawables = [...rig.panels],
    sequence = layers.slice();
  for (const [i, plate] of inserts.entries()) {
    const [l, b, r, t] = plate.bounds;
    drawables.push({
      vertices: Float32Array.of(l, b, r, b, r, t, l, t),
      uv: Float32Array.of(0, 0, 1, 0, 1, 1, 0, 1),
      indices: Uint16Array.of(0, 1, 2, 0, 2, 3),
    });
    sequence.push([-1 - i, plate.z]);
  }
  const stack = sequence.map((l, i) => i).sort((a, b) => sequence[a][1] - sequence[b][1]);
  $("context").parentElement.hidden = inserts.length === 0;
  let drawMesh = () => {};
  if (gl) {
    const program = gl.createProgram();
    function shader(kind, src) {
      const sh = gl.createShader(kind);
      gl.shaderSource(sh, src);
      gl.compileShader(sh);
      if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(sh));
      gl.attachShader(program, sh);
    }
    shader(
      gl.VERTEX_SHADER,
      "attribute vec2 pos,uv;uniform vec4 view;varying vec2 v;void main(){v=vec2(uv.x,1.-uv.y);gl_Position=vec4((pos-view.xy)*view.zw,0.,1.);}",
    );
    shader(
      gl.FRAGMENT_SHADER,
      "precision mediump float;uniform sampler2D tex;varying vec2 v;void main(){gl_FragColor=texture2D(tex,v);}",
    );
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(program));
    gl.useProgram(program);
    const position = gl.getAttribLocation(program, "pos"),
      uv = gl.getAttribLocation(program, "uv");
    const view = gl.getUniformLocation(program, "view");
    gl.enableVertexAttribArray(position);
    gl.enableVertexAttribArray(uv);
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
    function buffer(target, content, usage = gl.STATIC_DRAW) {
      const b = gl.createBuffer();
      gl.bindBuffer(target, b);
      gl.bufferData(target, content, usage);
      return b;
    }
    for (const p of drawables) {
      slots.push({
        v: buffer(gl.ARRAY_BUFFER, p.vertices, gl.DYNAMIC_DRAW),
        t: buffer(gl.ARRAY_BUFFER, p.uv),
        f: buffer(gl.ELEMENT_ARRAY_BUFFER, p.indices),
      });
    }
    drawMesh = (w, h, s, x, y) => {
      gl.viewport(0, 0, w, h);
      gl.clear(gl.COLOR_BUFFER_BIT);
      gl.uniform4f(view, x, y, (s * 2) / w, (s * 2) / h);
      for (const i of stack) {
        if (i >= rig.panels.length && !$("context").checked) continue;
        const t = atlas.get(sequence[i][0]);
        if (!t) continue;
        const slot = slots[i],
          p = drawables[i];
        gl.bindTexture(gl.TEXTURE_2D, t);
        gl.bindBuffer(gl.ARRAY_BUFFER, slot.v);
        gl.bufferSubData(gl.ARRAY_BUFFER, 0, p.vertices);
        gl.vertexAttribPointer(position, 2, gl.FLOAT, false, 0, 0);
        gl.bindBuffer(gl.ARRAY_BUFFER, slot.t);
        gl.vertexAttribPointer(uv, 2, gl.FLOAT, false, 0, 0);
        gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, slot.f);
        gl.drawElements(gl.TRIANGLES, p.indices.length, gl.UNSIGNED_SHORT, 0);
      }
    };
  }
  const units = [
    ["Fréquence", "Hz", 0.5, 7, 0.01],
    ["Amortissement", "", 0.28, 1.3, 0.01],
    ["Balancement", "px", 0, 200, 1],
    ["Rebond", "px", 0, 100, 1],
    ["Écart latéral", "", -1, 1, 0.01],
  ];
  const selected = () => Number($("lock").value);
  spec.drivers.forEach(({ id }, i) => $("lock").add(new Option(id, i)));
  for (const page of new Set(layers.map((l) => l[0])))
    $("atlas").add(new Option("Atlas " + page, page));
  $("file").disabled = !gl;
  async function load(page, url) {
    const idx = layers.findIndex((l) => l[0] === page);
    const [w, h] = idx < 0 ? [] : spec.panels[idx].sheet;
    try {
      const image = new Image();
      image.src = url;
      await image.decode();
      if (w && (image.naturalWidth !== w || image.naturalHeight !== h)) throw Error();
      if (atlas.has(page)) gl.deleteTexture(atlas.get(page));
      const tex = gl.createTexture();
      atlas.set(page, tex);
      gl.bindTexture(gl.TEXTURE_2D, tex);
      for (const param of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T])
        gl.texParameteri(gl.TEXTURE_2D, param, gl.CLAMP_TO_EDGE);
      for (const param of [gl.TEXTURE_MAG_FILTER, gl.TEXTURE_MIN_FILTER])
        gl.texParameteri(gl.TEXTURE_2D, param, gl.LINEAR);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, image);
      dirty = true;
      if (page >= 0) $("hint").textContent = "Atlas " + page + " visible.";
    } catch {
      $("hint").textContent = w
        ? "Choisis une image de " + w + " × " + h + " pixels."
        : "Image indisponible.";
    }
  }
  $("file").onchange = async () => {
    const file = $("file").files[0];
    if (!file) return;
    const url = URL.createObjectURL(file);
    try {
      await load(Number($("atlas").value), url);
    } finally {
      URL.revokeObjectURL(url);
      $("file").value = "";
    }
  };
  let elapsed = 0,
    previous = performance.now(),
    paused = false,
    drag = null,
    stopped = null;
  function restart() {
    elapsed = 0;
    rig.last = null;
    drag = null;
    stopped = null;
    previous = performance.now();
  }
  function setDriver(i) {
    const d = rig.strands[i],
      [f, damp, travel, lift, spread] = data.response[i];
    Object.assign(d, { omega: 2 * Math.PI * f, damping: damp, travel, lift, spread });
  }
  function controls() {
    const index = selected(),
      row = data.response[index];
    $("sliders").replaceChildren();
    const driver = spec.drivers[index];
    $("info").textContent = driver.path ? "Zone du volume principal" : "Brin libre";
    units.forEach(([label, unit, low, high, step], i) => {
      const holder = document.createElement("label"),
        head = document.createElement("span");
      const slider = document.createElement("input"),
        output = document.createElement("output");
      head.className = "row";
      head.append(label, output);
      slider.type = "range";
      slider.min = low;
      slider.max = Math.max(high, original[index][i]);
      slider.step = step;
      slider.value = row[i];
      slider.setAttribute("aria-label", label);
      holder.append(head, slider);
      const refresh = () => {
        output.textContent = row[i].toLocaleString("fr-FR") + " " + unit;
      };
      refresh();
      slider.oninput = () => {
        row[i] = Number(slider.value);
        setDriver(index);
        refresh();
      };
      $("sliders").append(holder);
    });
  }
  $("lock").onchange = controls;
  $("resetOne").onclick = () => {
    data.response[selected()] = original[selected()].slice();
    setDriver(selected());
    controls();
    restart();
  };
  $("reset").onclick = () => {
    data.response = structuredClone(original);
    data.response.forEach((v, i) => setDriver(i));
    controls();
    restart();
  };
  $("play").onclick = () => {
    paused = !paused;
    $("play").textContent = paused ? "Reprendre" : "Pause";
  };
  $("action").onchange = $("replay").onclick = () => {
    restart();
    if (paused) $("play").click();
  };
  $("save").onclick = () => {
    spec.drivers.forEach((d, i) => (d.response = data.response[i]));
    const url = URL.createObjectURL(
      new Blob([JSON.stringify(spec, null, 2) + "\n"], { type: "application/json" }),
    );
    const a = document.createElement("a");
    a.href = url;
    a.download = "hair-profile.json";
    document.body.append(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 2000);
  };
  controls();
  function point(e) {
    const b = $("stage").getBoundingClientRect();
    const clip = (x) => Math.min(1, Math.max(-1, x));
    return {
      x: clip((2 * (e.clientX - b.left)) / b.width - 1),
      y: clip((2 * (e.clientY - b.top)) / b.height - 1),
    };
  }
  $("stage").onpointerdown = (e) => {
    $("stage").setPointerCapture(e.pointerId);
    if (paused) $("play").click();
    drag = point(e);
  };
  $("stage").onpointermove = (e) => {
    if (drag) drag = point(e);
  };
  $("stage").onlostpointercapture = () => {
    drag = null;
    stopped = elapsed;
  };
  const xs = [],
    ys = [];
  for (const a of input)
    for (let k = 0; k < a.length; k += 2) {
      xs.push(a[k]);
      ys.push(a[k + 1]);
    }
  const left = Math.min(...xs),
    top = Math.max(...ys),
    width = Math.max(...xs) - left,
    height = top - Math.min(...ys);
  const palette = ["#a1f2cf", "#80d5ff", "#ffa99b", "#fce08c", "#dfbeff", "#feb9d9", "#abaaff"];
  function draw(time) {
    const ratio = Math.min(2, window.devicePixelRatio || 1);
    const w = Math.round($("stage").clientWidth * ratio),
      h = Math.round($("stage").clientHeight * ratio);
    if (!w || !h) return;
    for (const el of [$("overlay"), $("mesh")])
      if (el.width !== w || el.height !== h) {
        el.width = w;
        el.height = h;
      }
    const scale = Math.min((0.7 * w) / width, (0.74 * h) / height);
    const t = time * 0.001,
      u = t % 3.6;
    const ramp = Math.max(0, Math.min(1, t * 3));
    const aim = {
      turn: { x: ramp * 0.83 * Math.sin(t * 3.1), y: ramp * 0.1 * Math.sin(t * 6.2) },
      bounce: { x: 0, y: ramp * 0.84 * Math.sin(t * 6.1) },
      shake: { x: Math.sin(24 * u) * Math.exp(-2.2 * u), y: Math.sin(19 * u) * Math.exp(-3 * u) * 0.6 },
      still: { x: 0, y: 0 },
    };
    const { x, y } =
      drag || (stopped !== null && time - stopped < 1400 ? aim.still : aim[$("action").value]);
    const midX = left + width / 2 - x * width * 0.105,
      midY = top - height / 2 + y * height * 0.11;
    // Motion on the neutral host. View compensations require the actual posed
    // character and are applied during full-character review.
    rig.step(time, true, x, y, 0.3 * x);
    rig.panels.forEach((p, i) => p.pose(input[i], rig.unit));
    drawMesh(w, h, scale, midX, midY);
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, w, h);
    ctx.translate(w / 2, h / 2);
    ctx.scale(scale, -scale);
    ctx.translate(-midX, -midY);
    const px = ratio / scale;
    let tip = 0;
    const name = spec.drivers[selected()].id;
    const segment = (v, i) => ctx.lineTo(v[2 * i], v[2 * i + 1]);
    let color = 0;
    for (const i of order) {
      const p = rig.panels[i],
        v = p.vertices;
      if ($("grid").checked || !atlas.has(layers[i][0])) {
        ctx.lineWidth = 0.6 * px;
        ctx.strokeStyle = $("grid").checked ? "#b6d5e549" : "#96ccdd22";
        ctx.beginPath();
        for (let k = 0; k < p.indices.length; k += 3) {
          const a = p.indices[k],
            b = p.indices[k + 1],
            c = p.indices[k + 2];
          ctx.moveTo(v[a * 2], v[a * 2 + 1]);
          segment(v, b);
          segment(v, c);
          ctx.closePath();
        }
        ctx.stroke();
      }
      for (const q of data.panels[i].probes) {
        const focus = q.id === name;
        if (focus)
          tip =
            Math.hypot(v[2 * q.tip] - p.base[2 * q.tip], v[2 * q.tip + 1] - p.base[2 * q.tip + 1]) /
            rig.unit;
        const shade = palette[color++ % palette.length];
        if (!$("guides").checked) continue;
        ctx.globalAlpha = focus ? 1 : 0.64;
        ctx.lineWidth = (focus ? 3 : 1.55) * px;
        ctx.fillStyle = shade;
        ctx.strokeStyle = shade;
        ctx.beginPath();
        ctx.moveTo(v[2 * q.root], v[2 * q.root + 1]);
        if (q.path) for (const j of q.path) segment(v, j);
        else for (let j = q.root + q.stride; j <= q.tip; j += q.stride) segment(v, j);
        ctx.stroke();
        for (const j of [q.root, q.tip]) {
          ctx.beginPath();
          ctx.arc(v[2 * j], v[2 * j + 1], px * (focus ? 4.7 : 3), 0, Math.PI * 2);
          if (j === q.tip) ctx.fill();
          else ctx.stroke();
        }
        ctx.globalAlpha = 1;
      }
    }
    $("meter").textContent = name + "  ·  " + tip.toFixed(1) + " px";
  }
  let dirty = true;
  if (gl && Object.keys(pages).length) {
    $("guides").checked = false;
    for (const [page, url] of Object.entries(pages)) load(Number(page), url);
    inserts.forEach((plate, i) => load(-1 - i, plate.png));
  }
  for (const name of ["resize", "input", "change", "click"])
    window.addEventListener(name, () => {
      dirty = true;
    });
  function loop(t) {
    requestAnimationFrame(loop);
    if (document.hidden || (paused && !dirty) || (!dirty && t - previous < 1000 / 40)) return;
    dirty = false;
    const dt = Math.max(0, Math.min(64, t - previous));
    previous = t;
    if (!paused) elapsed += dt * ($("slow").checked ? 0.25 : 1);
    draw(elapsed);
  }
  requestAnimationFrame(loop);
})();
