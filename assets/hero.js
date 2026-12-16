/* The living photograph.
   One WebGL pass re-lights the real photo: candles catch one after another, the
   photographed flames waver, steam leaves the compresses and the bowl water moves.
   A second 2D canvas drops frangipani through the frame. Without WebGL, or with
   reduced motion, the plain photograph stays. */
(function () {
  "use strict";
  var scene = document.getElementById("scene");
  if (!scene || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  var photo = scene.querySelector("img");
  var fx = scene.querySelector(".fx");
  var pc = scene.querySelector(".petals");

  // Positions measured on each photograph, as fractions of its width and height.
  var LAYOUT = {
    wide: {
      flames: [[786, 462], [905, 536], [1160, 219]], steam: [[822, 178], [955, 112]],
      bowl: [1060, 372, 165, 88], size: [1376, 768], focus: [0.68, 0.6], flameH: 26
    },
    tall: {
      flames: [[551, 1139], [638, 1110]], steam: [[118, 838], [201, 765]],
      bowl: [390, 968, 158, 62], size: [768, 1376], focus: [0.5, 1.0], flameH: 24
    }
  };

  var VS = "attribute vec2 p;varying vec2 s;void main(){s=vec2(p.x*.5+.5,.5-p.y*.5);gl_Position=vec4(p,0.,1.);}";
  var FS = [
    "precision highp float;",
    "varying vec2 s;uniform sampler2D tex;",
    "uniform vec2 off,scl,img;uniform float t,push;",
    "uniform vec3 fl[3];uniform vec2 st[2];uniform vec4 bowl;uniform float fh;",
    "float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}",
    "float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);",
    " return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}",
    "float fbm(vec2 p){float v=0.,a=.5;for(int i=0;i<4;i++){v+=a*n(p);p=p*2.03+vec2(1.7,9.2);a*=.5;}return v;}",
    "void main(){",
    " vec2 uv=off+s*scl;",
    " uv=(uv-vec2(.7,.62))/push+vec2(.7,.62);",
    " vec2 px=uv*img;",
    // water in the brass bowl
    " vec2 b=(px-bowl.xy)/bowl.zw;float w=smoothstep(1.,.35,length(b));",
    " vec2 rip=vec2(sin(px.y*.09+t*1.3)+sin((px.x+px.y)*.05-t*.9),cos(px.x*.07-t*1.1))*1.1*w;",
    " vec2 q=px+rip;float light=0.,glow=0.,hide=1.;vec3 halo=vec3(0.);",
    " for(int i=0;i<3;i++){",
    "  if(fl[i].x<0.)continue;",
    "  vec2 d=px-fl[i].xy;float on=fl[i].z;",
    "  float flick=.82+.3*n(vec2(t*7.+float(i)*13.,float(i)))+.1*sin(t*19.+float(i)*4.);",
    // bend the photographed flame: nothing moves at the wick, most at the tip
    "  float up=clamp((fh*.75-d.y)/(fh*1.9),0.,1.);",
    "  float m=smoothstep(1.,.2,length(d/vec2(fh*.75,fh*1.5)));",
    "  float sway=(n(vec2(t*4.+float(i)*7.,d.y*.06))-.5)*11.+sin(t*9.+d.y*.11+float(i))*1.4;",
    "  q.x+=sway*up*up*m;",
    "  q.y+=(n(vec2(t*6.,float(i)*3.))-.5)*9.*up*m;",
    "  float r=length(d*vec2(1.,1.15));",
    "  light+=on*flick*exp(-r*r/(img.x*img.x*.045));",
    "  halo+=on*flick*vec3(1.,.55,.18)*(exp(-r*r/(fh*fh*5.))*.13+exp(-r*r/(fh*fh*60.))*.045);",
    "  hide*=1.-(1.-on)*smoothstep(1.,.45,length((d+vec2(0.,fh*.15))/vec2(fh*.6,fh*1.15)));",
    " }",
    " vec3 c=texture2D(tex,q/img).rgb;",
    " if(hide<1.){vec2 o=vec2(fh*1.15,0.);vec3 beside=(texture2D(tex,(q+o)/img).rgb+texture2D(tex,(q-o)/img).rgb)*.5;c=mix(c,beside,1.-hide);}",
    " float lit=(fl[0].z+fl[1].z+max(fl[2].z,0.))/(fl[2].x<0.?2.:3.);",
    " c*=mix(vec3(.16,.17,.24),vec3(.94),smoothstep(0.,1.,lit));",
    " c*=1.+light*vec3(.13,.06,.01)-.09*lit;",
    " c+=halo;",
    // steam
    " float steam=0.;",
    " for(int i=0;i<2;i++){",
    "  vec2 d=px-st[i];float rise=-d.y/(img.y*.24);",
    "  if(rise>0.&&rise<1.){",
    "   float x=d.x+(fbm(vec2(rise*3.-t*.35,float(i)*5.))-.5)*70.*rise;",
    "   float wd=10.+rise*34.;",
    "   float puff=fbm(vec2(x*.045,d.y*.022+t*.75)+float(i)*3.);",
    "   steam+=exp(-x*x/(wd*wd))*smoothstep(.28,.82,puff)*smoothstep(0.,.14,rise)*(1.-rise);",
    "  }",
    " }",
    " c+=steam*vec3(.62,.54,.46)*.55*lit;",
    // glints on the water, then grain
    " c+=w*pow(n(px*.11+vec2(t*.8,-t*.5)),9.)*vec3(1.,.72,.4)*.55*lit;",
    " c+=(h(s*1000.+fract(t))-.5)*.022;",
    " gl_FragColor=vec4(c,1.);}"
  ].join("\n");

  var gl = fx.getContext("webgl", { antialias: false, alpha: false, powerPreference: "low-power" });
  var ctx = pc.getContext("2d");
  if (!gl || !ctx) return;

  function shader(type, src) {
    var sh = gl.createShader(type);
    gl.shaderSource(sh, src); gl.compileShader(sh);
    return gl.getShaderParameter(sh, gl.COMPILE_STATUS) ? sh : null;
  }
  var vs = shader(gl.VERTEX_SHADER, VS), fsh = shader(gl.FRAGMENT_SHADER, FS);
  if (!vs || !fsh) return;
  var prog = gl.createProgram();
  gl.attachShader(prog, vs); gl.attachShader(prog, fsh); gl.linkProgram(prog);
  if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) return;
  gl.useProgram(prog);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0);
  gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  var U = {};
  ["off", "scl", "img", "t", "push", "fl", "st", "bowl", "fh"].forEach(function (k) {
    U[k] = gl.getUniformLocation(prog, k);
  });

  var tex = gl.createTexture(), L, loadedSrc = "", ready = false;
  function upload() {
    var src = photo.currentSrc || photo.src;
    if (!photo.complete || !photo.naturalWidth || src === loadedSrc) return;
    loadedSrc = src;
    L = /hero-tall/.test(src) ? LAYOUT.tall : LAYOUT.wide;
    gl.bindTexture(gl.TEXTURE_2D, tex);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    try { gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, photo); }
    catch (err) { return; }
    var st = [];
    L.steam.forEach(function (p) { st.push(p[0], p[1]); });
    gl.uniform2fv(U.st, st);
    gl.uniform2f(U.img, L.size[0], L.size[1]);
    gl.uniform4f(U.bowl, L.bowl[0], L.bowl[1], L.bowl[2], L.bowl[3]);
    gl.uniform1f(U.fh, L.flameH);
    ready = true;
    size();
  }

  var W = 0, H = 0, dpr = 1;
  function size() {
    W = scene.clientWidth; H = scene.clientHeight;
    dpr = Math.min(devicePixelRatio || 1, 1.5);
    fx.width = pc.width = Math.round(W * dpr);
    fx.height = pc.height = Math.round(H * dpr);
    gl.viewport(0, 0, fx.width, fx.height);
    if (!L) return;
    // same crop as CSS object-fit: cover with the matching object-position
    var k = Math.max(W / L.size[0], H / L.size[1]);
    var sx = W / (L.size[0] * k), sy = H / (L.size[1] * k);
    gl.uniform2f(U.scl, sx, sy);
    gl.uniform2f(U.off, (1 - sx) * L.focus[0], (1 - sy) * L.focus[1]);
  }

  // frangipani
  var bloom = new Image(), soft = new Image();
  bloom.src = "assets/img/frangipani.webp";
  soft.src = "assets/img/frangipani-soft.webp";
  var petals = [];
  function spawn(i, first) {
    var near = i % 4 === 2;
    return {
      near: near,
      x: 0.35 + Math.random() * 0.68,
      y: first ? Math.random() * 1.1 - 0.5 : -0.12,
      s: near ? 96 + Math.random() * 40 : 30 + Math.random() * 24,
      v: (near ? 0.05 : 0.026) + Math.random() * 0.018,
      a: Math.random() * 6.28, spin: (Math.random() - 0.5) * 0.7,
      flip: Math.random() * 6.28, fv: 0.5 + Math.random() * 0.9,
      sway: Math.random() * 6.28
    };
  }
  var count = innerWidth < 700 ? 4 : 7;
  for (var i = 0; i < count; i++) petals.push(spawn(i, true));

  function drawPetals(t, dt, lit) {
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, W, H);
    var tall = W / H < 0.85;
    var scale = W < 700 ? 0.7 : 1;
    for (var i = 0; i < petals.length; i++) {
      var p = petals[i];
      p.y += p.v * dt; p.a += p.spin * dt; p.flip += p.fv * dt;
      if (p.y > 1.12) p = petals[i] = spawn(i, false);
      var im = p.near ? soft : bloom;
      if (!im.complete || !im.naturalWidth) continue;
      // on phones keep flowers to the edges so they never cross the words
      var fx0 = tall ? (i % 2 ? 0.02 + (p.x - 0.35) * 0.05 : 0.99 - (p.x - 0.35) * 0.05) : p.x;
      var x = fx0 * W + Math.sin(t * 0.6 + p.sway) * 26 * scale;
      var y = p.y * H;
      var s = p.s * scale;
      ctx.save();
      ctx.translate(x, y);
      ctx.rotate(p.a);
      var turn = Math.cos(p.flip);
      ctx.scale(1, 0.35 + 0.65 * Math.abs(turn));
      ctx.globalAlpha = (p.near ? 0.5 : 0.86) * (0.15 + 0.85 * lit) * Math.min(1, (1.08 - p.y) * 5);
      ctx.drawImage(im, -s / 2, -s / 2, s, s);
      ctx.restore();
    }
  }

  function ease(x) { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); }

  var start = 0, last = 0, raf = 0, visible = true;
  function frame(now) {
    raf = 0;
    if (!visible || document.hidden) return;
    if (ready) {
      if (!start) { start = now; scene.classList.add("live"); }
      var t = (now - start) / 1000, dt = Math.min(0.05, (now - (last || now)) / 1000);
      var fl = [], lit = 0, n = L.flames.length;
      for (var i = 0; i < 3; i++) {
        if (i < n) {
          var on = ease((t - 0.35 - i * 0.55) / 0.7);
          lit += on / n;
          fl.push(L.flames[i][0], L.flames[i][1], on);
        } else fl.push(-1, -1, -1);
      }
      gl.uniform3fv(U.fl, fl);
      gl.uniform1f(U.t, t % 600);
      // a slow push in as the room lights, then a breath
      gl.uniform1f(U.push, 1.012 + 0.045 * (1 - Math.pow(1 - Math.min(t / 7, 1), 3)) + 0.004 * Math.sin(t * 0.25));
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      drawPetals(t, dt, lit);
    }
    last = now;
    raf = requestAnimationFrame(frame);
  }
  function wake() { if (!raf && visible && !document.hidden) { last = 0; raf = requestAnimationFrame(frame); } }

  function stop() { cancelAnimationFrame(raf); raf = 0; ready = false; scene.classList.remove("live"); ctx.clearRect(0, 0, pc.width, pc.height); }
  fx.addEventListener("webglcontextlost", stop);

  photo.addEventListener("load", function () { upload(); wake(); });
  upload();
  addEventListener("resize", size);
  document.addEventListener("visibilitychange", wake);
  new IntersectionObserver(function (es) { visible = es[0].isIntersecting; wake(); }).observe(scene);
  wake();
})();
