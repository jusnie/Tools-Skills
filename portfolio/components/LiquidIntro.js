"use client";
/**
 * The liquid intro ported from website-intro-liquid.html.
 *
 * The overlay is built in an effect rather than rendered as JSX: if it shipped
 * in the markup, a page that never hydrates (JS off, a crash) would stay covered
 * by a fixed, full-screen element forever. Here the worst case is that the
 * intro simply does not play.
 *
 * One canvas paints a WebGL fBm backdrop, a second holds the low-res metaball
 * pass, and the logo is extruded by hand in 2D projection. It runs for about
 * five seconds: coalesce, ripple, orbit, then a liquid wave rises and swallows
 * it. Reduced motion gets one static frame and a short hold.
 */

import { useEffect } from "react";

function runLiquidIntro(root, onFinished) {
  var cv = root.querySelector('canvas');
  var ctx = cv.getContext('2d');

  // Offscreen WebGL canvas for silky crimson-obsidian ferrofluid backdrop
  var glCv = document.createElement('canvas');
  var gl = glCv.getContext('webgl', { alpha: false, antialias: false });
  var glProg = null, uTime = null, uRes = null, uMouse = null;

  // Offscreen low-res metaball canvas (140x140 for locked 60fps on desktop & mobile)
  var mbCv = document.createElement('canvas');
  mbCv.width = 140; mbCv.height = 140;
  var mbCtx = mbCv.getContext('2d', { willReadFrequently: true });

  if (gl) {
    var vsSrc = 'attribute vec2 p;void main(){gl_Position=vec4(p,0.0,1.0);}';
    var fsSrc = [
      'precision mediump float;',
      'uniform float u_t;',
      'uniform vec2 u_res;',
      'uniform vec2 u_m;',
      'float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}',
      'float noise(vec2 p){',
      '  vec2 i=floor(p), f=fract(p);',
      '  f=f*f*(3.0-2.0*f);',
      '  return mix(mix(hash(i),hash(i+vec2(1.0,0.0)),f.x),',
      '             mix(hash(i+vec2(0.0,1.0)),hash(i+vec2(1.0,1.0)),f.x),f.y);',
      '}',
      'float fbm(vec2 p){',
      '  float v=0.0, a=0.5;',
      '  mat2 rot=mat2(0.8,-0.6,0.6,0.8);',
      '  for(int i=0;i<4;i++){v+=a*noise(p);p=rot*p*2.05;a*=0.5;}',
      '  return v;',
      '}',
      'void main(){',
      '  vec2 uv=gl_FragCoord.xy/u_res;',
      '  vec2 p=(uv-0.5)*vec2(u_res.x/u_res.y,1.0)*2.35;',
      '  p-=u_m*0.24;',
      '  float t=u_t*0.42;',
      '  vec2 q=vec2(fbm(p+vec2(0.0,t)), fbm(p+vec2(5.2,-t*0.82)));',
      '  vec2 r=vec2(fbm(p+2.8*q+vec2(1.7,9.2)+0.44*t), fbm(p+2.8*q+vec2(8.3,2.8)-0.38*t));',
      '  float f=fbm(p+2.35*r);',
      '  float dist=length(uv-0.5);',
      '  vec3 obsidian=vec3(0.022,0.022,0.034);',
      '  vec3 velvet=vec3(0.42,0.02,0.065);',
      '  vec3 molten=vec3(0.95,0.08,0.18);',
      '  vec3 col=mix(obsidian, velvet, smoothstep(0.20,0.65,f));',
      '  col=mix(col, molten, smoothstep(0.58,0.90,f)*0.88);',
      '  float ridge=pow(clamp(1.0-abs(f-0.66)*5.0,0.0,1.0),3.0);',
      '  col+=vec3(1.0,0.40,0.45)*ridge*0.32;',
      '  col*=1.16-smoothstep(0.16,0.94,dist)*0.84;',
      '  gl_FragColor=vec4(col,1.0);',
      '}'
    ].join('\n');

    function compile(type, src) {
      var sh = gl.createShader(type);
      gl.shaderSource(sh, src);
      gl.compileShader(sh);
      return gl.getShaderParameter(sh, gl.COMPILE_STATUS) ? sh : null;
    }
    var vs = compile(gl.VERTEX_SHADER, vsSrc);
    var fs = compile(gl.FRAGMENT_SHADER, fsSrc);
    if (vs && fs) {
      glProg = gl.createProgram();
      gl.attachShader(glProg, vs);
      gl.attachShader(glProg, fs);
      gl.linkProgram(glProg);
      if (gl.getProgramParameter(glProg, gl.LINK_STATUS)) {
        gl.useProgram(glProg);
        var buf = gl.createBuffer();
        gl.bindBuffer(gl.ARRAY_BUFFER, buf);
        gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1, 1,-1, -1,1, 1,1]), gl.STATIC_DRAW);
        var loc = gl.getAttribLocation(glProg, 'p');
        gl.enableVertexAttribArray(loc);
        gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
        uTime = gl.getUniformLocation(glProg, 'u_t');
        uRes = gl.getUniformLocation(glProg, 'u_res');
        uMouse = gl.getUniformLocation(glProg, 'u_m');
      } else glProg = null;
    }
  }

  var WAVE_START = 2850;
  var WAVE_DUR   = 2300;

  var oldOverflow = document.documentElement.style.overflow;
  document.documentElement.style.overflow = 'hidden';

  var W = 0, H = 0, DPR = 1, raf = 0, start = 0, finished = false, doneTimer = 0;
  var mouseX = 0, mouseY = 0, targetMX = 0, targetMY = 0;

  // Reference-accurate chamfered "C" + floating cube
  var C_POLY = [
    [-195, -92], [-108, -172], [138, -172], [186, -118], [142, -52],
    [-46, -52], [-66, -30], [-66, 32], [-46, 54], [148, 54],
    [194, 114], [136, 174], [-108, 174], [-195, 94]
  ];
  var C_HIGHLIGHT = [[-156, -74], [-92, -138], [8, -138], [-48, -110], [-106, -56]];
  var DOT_POLY = [[206, -124], [290, -124], [290, -38], [206, -38]];
  var CX_OFF = -32, CY_OFF = 0;

  // Metaball coalesce droplets (in 140x140 metaball space)
  var mbDrops = [
    { ang: -2.4, dist: 58, r: 18, delay: 0 },
    { ang: -1.1, dist: 54, r: 15, delay: 35 },
    { ang:  0.2, dist: 57, r: 17, delay: 15 },
    { ang:  1.4, dist: 55, r: 19, delay: 55 },
    { ang:  2.6, dist: 60, r: 16, delay: 25 },
    { ang: -0.4, dist: 52, r: 14, delay: 75 }
  ];

  // Orbiting glossy liquid droplets around the 3D logo
  var orbitDrops = [
    { a: 0.4, rx: 278, ry: 206, sp:  0.92, r: 10.5 },
    { a: 2.3, rx: 312, ry: 232, sp: -0.72, r: 7.5 },
    { a: 4.1, rx: 255, ry: 192, sp:  1.12, r: 6.5 },
    { a: 5.4, rx: 334, ry: 246, sp: -0.60, r: 9.0 }
  ];

  // Connected stalactite liquid drips + detached falling beads on the rising wave
  var tendrils = [];
  for (var ti = 0; ti < 11; ti++) {
    tendrils.push({
      u: (ti + 0.35 + Math.random() * 0.3) / 11,
      w: 16 + Math.random() * 20,
      len: 44 + Math.random() * 72,
      detach: 0.40 + Math.random() * 0.24,
      r: 7 + Math.random() * 9
    });
  }

  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function smoothstep(t) { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); }
  function easeOutCubic(t) { t = clamp(t, 0, 1); return 1 - Math.pow(1 - t, 3); }
  function easeOutQuart(t) { t = clamp(t, 0, 1); return 1 - Math.pow(1 - t, 4); }
  function easeInOutCubic(t) { t = clamp(t, 0, 1); return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }
  function easeInOutQuint(t) { t = clamp(t, 0, 1); return t < 0.5 ? 16 * t * t * t * t * t : 1 - Math.pow(-2 * t + 2, 5) / 2; }
  function easeOutBackSoft(t) {
    t = clamp(t, 0, 1);
    var c1 = 1.20, c3 = c1 + 1;
    return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2);
  }

  function resize() {
    DPR = Math.min(window.devicePixelRatio || 1, 2);
    W = window.innerWidth;
    H = window.innerHeight;
    cv.width = Math.round(W * DPR);
    cv.height = Math.round(H * DPR);
    ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
    glCv.width = Math.max(2, Math.round(W * 0.5));
    glCv.height = Math.max(2, Math.round(H * 0.5));
    if (gl) gl.viewport(0, 0, glCv.width, glCv.height);
  }

  function onMove(e) {
    var x = e.touches ? e.touches[0].clientX : e.clientX;
    var y = e.touches ? e.touches[0].clientY : e.clientY;
    targetMX = (x / Math.max(1, W) - 0.5) * 2;
    targetMY = (y / Math.max(1, H) - 0.5) * 2;
  }

  function done() {
    if (finished) return;
    finished = true;
    cancelAnimationFrame(raf);
    if (doneTimer) clearTimeout(doneTimer);
    root.removeEventListener('pointerdown', done);
    removeEventListener('resize', resize);
    removeEventListener('mousemove', onMove);
    removeEventListener('touchmove', onMove);
    document.documentElement.style.overflow = oldOverflow;
    root.remove();
    if (onFinished) onFinished();
  }

  // ── 3D Extruded Logo Engine (with warm crimson bounce light on silver sides!) ──
  function rotate3D(x, y, z, rx, ry, rz) {
    var cz = Math.cos(rz), sz = Math.sin(rz);
    var x1 = x * cz - y * sz, y1 = x * sz + y * cz, z1 = z;
    var cy = Math.cos(ry), sy = Math.sin(ry);
    var x2 = x1 * cy + z1 * sy, y2 = y1, z2 = -x1 * sy + z1 * cy;
    var cx = Math.cos(rx), sx = Math.sin(rx);
    return [x2, y2 * cx - z2 * sx, y2 * sx + z2 * cx];
  }

  function project(p, cx, cy, scale) {
    var k = 980 / (980 - p[2]);
    return [cx + p[0] * scale * k, cy + p[1] * scale * k, p[2], k];
  }

  function drawPolyPath(pts) {
    ctx.beginPath();
    ctx.moveTo(pts[0][0], pts[0][1]);
    for (var i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]);
    ctx.closePath();
  }

  function drawExtrudedShape(poly, depth, rx, ry, rz, cx, cy, scale, offset3D, shinePhase, highlightPoly) {
    var halfD = depth * 0.5, n = poly.length;
    var front3 = [], back3 = [], front2 = [], back2 = [];
    for (var i = 0; i < n; i++) {
      var lx = poly[i][0] + CX_OFF + offset3D[0];
      var ly = poly[i][1] + CY_OFF + offset3D[1];
      var pf = rotate3D(lx, ly,  halfD + offset3D[2], rx, ry, rz);
      var pb = rotate3D(lx, ly, -halfD + offset3D[2], rx, ry, rz);
      front3.push(pf); back3.push(pb);
      front2.push(project(pf, cx, cy, scale));
      back2.push(project(pb, cx, cy, scale));
    }

    var L = [-0.52, -0.64, 0.56];
    var quads = [];
    for (var i = 0; i < n; i++) {
      var j = (i + 1) % n;
      var a = front3[i], b = front3[j], c = back3[j], d = back3[i];
      var ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2];
      var vx = d[0] - a[0], vy = d[1] - a[1], vz = d[2] - a[2];
      var nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
      var nl = Math.hypot(nx, ny, nz) || 1;
      quads.push({
        pts: [front2[i], front2[j], back2[j], back2[i]],
        z: (a[2] + b[2] + c[2] + d[2]) * 0.25,
        shade: clamp((nx * L[0] + ny * L[1] + nz * L[2]) / nl, -1, 1)
      });
    }
    quads.sort(function (q1, q2) { return q1.z - q2.z; });

    ctx.save();
    ctx.shadowColor = 'rgba(0, 0, 0, 0.62)';
    ctx.shadowBlur = 46 * scale;
    ctx.shadowOffsetY = 26 * scale;
    drawPolyPath(back2);
    ctx.fillStyle = '#07080b';
    ctx.fill();
    ctx.restore();

    ctx.lineJoin = 'round'; ctx.lineCap = 'round';
    drawPolyPath(back2);
    ctx.fillStyle = '#090a0d'; ctx.fill();
    ctx.lineWidth = Math.max(4, 13 * scale); ctx.strokeStyle = '#07080a'; ctx.stroke();

    // Brushed metallic silver-grey side walls with subtle molten crimson bounce tint
    for (var q = 0; q < quads.length; q++) {
      var item = quads[q];
      var lum = Math.round(142 + item.shade * 58);
      var r = clamp(lum + 10, 92, 224);
      var g = clamp(lum, 86, 214);
      var bl = clamp(lum + 4, 88, 218);
      drawPolyPath(item.pts);
      ctx.fillStyle = 'rgb(' + r + ',' + g + ',' + bl + ')';
      ctx.fill();
      ctx.lineWidth = Math.max(2.5, 6.5 * scale); ctx.strokeStyle = '#0a0b0e'; ctx.stroke();
    }

    ctx.save();
    drawPolyPath(front2);
    var fg = ctx.createLinearGradient(cx - 210 * scale, cy - 190 * scale, cx + 210 * scale, cy + 190 * scale);
    fg.addColorStop(0, '#ff2c40');
    fg.addColorStop(0.55, '#fc1c30');
    fg.addColorStop(1, '#c20a1c');
    ctx.fillStyle = fg; ctx.fill();
    ctx.lineWidth = Math.max(3, 9.5 * scale); ctx.strokeStyle = '#090a0d'; ctx.stroke();
    ctx.clip();

    if (highlightPoly) {
      var h2 = [];
      for (var k = 0; k < highlightPoly.length; k++) {
        var hp = rotate3D(highlightPoly[k][0] + CX_OFF + offset3D[0], highlightPoly[k][1] + CY_OFF + offset3D[1], halfD + 1 + offset3D[2], rx, ry, rz);
        h2.push(project(hp, cx, cy, scale));
      }
      drawPolyPath(h2);
      ctx.fillStyle = 'rgba(255, 255, 255, 0.96)';
      ctx.fill();
    }

    if (shinePhase > 0 && shinePhase < 1) {
      ctx.save();
      ctx.translate(cx + (-340 + shinePhase * 680) * scale, cy);
      ctx.rotate(0.42);
      var sg = ctx.createLinearGradient(-75 * scale, 0, 75 * scale, 0);
      sg.addColorStop(0, 'rgba(255,255,255,0)');
      sg.addColorStop(0.5, 'rgba(255,255,255,0.48)');
      sg.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.fillStyle = sg;
      ctx.fillRect(-75 * scale, -360 * scale, 150 * scale, 720 * scale);
      ctx.restore();
    }
    ctx.restore();
  }

  // ── True Gooey Metaball Coalesce Pass (0.0s - 0.85s) ──
  function drawMetaballCoalesce(t, cx, cy, scaleBase) {
    if (t >= 880) return;
    var S = 140, half = 70;
    mbCtx.clearRect(0, 0, S, S);
    var coreP = clamp((t - 160) / 440, 0, 1);
    var fadeOut = 1 - smoothstep((t - 480) / 360);
    if (fadeOut <= 0) return;

    function softBlob(x, y, r) {
      var g = mbCtx.createRadialGradient(x, y, 0, x, y, r);
      g.addColorStop(0, 'rgba(255, 28, 48, 1)');
      g.addColorStop(0.55, 'rgba(255, 28, 48, 0.55)');
      g.addColorStop(1, 'rgba(255, 28, 48, 0)');
      mbCtx.fillStyle = g;
      mbCtx.beginPath();
      mbCtx.arc(x, y, r, 0, Math.PI * 2);
      mbCtx.fill();
    }

    // Center liquid pool growing as droplets fuse
    if (coreP > 0) softBlob(half, half, 8 + easeOutCubic(coreP) * 28);

    for (var i = 0; i < mbDrops.length; i++) {
      var d = mbDrops[i];
      var dp = clamp((t - d.delay) / 560, 0, 1);
      var e = easeInOutCubic(dp);
      var dist = (1 - e) * d.dist;
      var dx = half + Math.cos(d.ang + e * 0.55) * dist;
      var dy = half + Math.sin(d.ang + e * 0.55) * dist;
      softBlob(dx, dy, d.r * (1 - 0.25 * e));
    }

    // Alpha-threshold the blurred field into a razor-sharp glossy liquid silhouette!
    var img = mbCtx.getImageData(0, 0, S, S);
    var px = img.data;
    for (var p = 0; p < px.length; p += 4) {
      var a = px[p + 3];
      if (a > 118) {
        // Specular core highlight where field density is highest
        var hi = clamp((a - 190) / 65, 0, 1);
        px[p]     = Math.round(252 + hi * 3);
        px[p + 1] = Math.round(24  + hi * 120);
        px[p + 2] = Math.round(44  + hi * 125);
        px[p + 3] = 255;
      } else {
        px[p + 3] = 0;
      }
    }
    mbCtx.putImageData(img, 0, 0);

    var drawSize = 520 * scaleBase;
    ctx.save();
    ctx.globalAlpha = fadeOut;
    ctx.shadowColor = 'rgba(252, 28, 48, 0.55)';
    ctx.shadowBlur = 24 * scaleBase;
    ctx.drawImage(mbCv, cx - drawSize * 0.5, cy - drawSize * 0.5, drawSize, drawSize);
    ctx.restore();
  }

  function waveY(u, baseY, amp, tSec, phaseShift) {
    return baseY
      + Math.sin(u * Math.PI * 2.2 + tSec * 3.5 + phaseShift) * amp
      + Math.sin(u * Math.PI * 4.7 - tSec * 2.8 + phaseShift * 1.4) * (amp * 0.46)
      + Math.cos(u * Math.PI * 7.6 + tSec * 4.2) * (amp * 0.20);
  }

  function buildLiquidClipPath(baseY, amp, tSec, phaseShift) {
    var segs = 56;
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.lineTo(W, 0);
    ctx.lineTo(W, waveY(1, baseY, amp, tSec, phaseShift));
    for (var i = segs; i >= 0; i--) {
      var u = i / segs;
      ctx.lineTo(u * W, waveY(u, baseY, amp, tSec, phaseShift));
    }
    ctx.closePath();
  }

  function drawGlossyDroplet(x, y, r, stretchY) {
    ctx.save();
    ctx.translate(x, y);
    ctx.scale(1, stretchY || 1);
    var g = ctx.createRadialGradient(-r * 0.3, -r * 0.35, r * 0.1, 0, 0, r);
    g.addColorStop(0, '#ff7885');
    g.addColorStop(0.45, '#fc1c30');
    g.addColorStop(1, '#5e040e');
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(0, 0, r, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = 'rgba(255,255,255,0.82)';
    ctx.beginPath();
    ctx.ellipse(-r * 0.28, -r * 0.32, r * 0.26, r * 0.15, -0.5, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }

  // Draw connected stretchy stalactite liquid tendril hanging off the rising wave
  function drawTendril(wx, wy, w, len, stretchP) {
    if (len < 4) return;
    var hw = w * 0.5;
    var tipY = wy + len;
    var bulbR = Math.max(4, w * 0.26 * (1 - 0.3 * stretchP));
    ctx.save();
    var g = ctx.createLinearGradient(wx, wy, wx, tipY);
    g.addColorStop(0, '#c81022');
    g.addColorStop(0.65, '#fc1c30');
    g.addColorStop(1, '#ff5c6c');
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.moveTo(wx - hw, wy - 2);
    ctx.bezierCurveTo(wx - hw * 0.45, wy + len * 0.35, wx - bulbR * 0.55, tipY - bulbR * 1.4, wx - bulbR, tipY - bulbR);
    ctx.arc(wx, tipY - bulbR, bulbR, Math.PI, 0, true);
    ctx.bezierCurveTo(wx + bulbR * 0.55, tipY - bulbR * 1.4, wx + hw * 0.45, wy + len * 0.35, wx + hw, wy - 2);
    ctx.closePath();
    ctx.fill();
    ctx.restore();
  }

  function drawFluidBackdrop(tSec) {
    if (gl && glProg) {
      gl.uniform1f(uTime, tSec);
      gl.uniform2f(uRes, glCv.width, glCv.height);
      gl.uniform2f(uMouse, mouseX, -mouseY);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      ctx.drawImage(glCv, 0, 0, W, H);
    } else {
      var bg = ctx.createRadialGradient(W * 0.5, H * 0.46, 0, W * 0.5, H * 0.5, Math.max(W, H) * 0.78);
      bg.addColorStop(0, '#c81224'); bg.addColorStop(0.48, '#550610'); bg.addColorStop(1, '#08080c');
      ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H);
    }
  }

  function drawLogoAndLiquidFX(t, tSec) {
    // Responsive scale safe on mobile portrait, tablet, & ultrawide desktop
    var scaleBase = Math.min(W * 0.74, H * 0.52, 460) / 480;
    var cx = W * 0.5;
    var cy = H * 0.5 + Math.sin(t * 0.0024) * 10 * scaleBase;

    // 1. Gooey Metaball Coalesce Entrance
    drawMetaballCoalesce(t, cx, cy, scaleBase);

    // 2. Dual Expanding Liquid Impact Ripples at coalesce moment
    var ripP = clamp((t - 440) / 920, 0, 1);
    if (ripP > 0 && ripP < 1) {
      var re = easeOutCubic(ripP);
      ctx.save();
      ctx.strokeStyle = 'rgba(255, 76, 94, ' + ((1 - ripP) * 0.60).toFixed(3) + ')';
      ctx.lineWidth = (1 - ripP) * 14 * scaleBase;
      ctx.beginPath();
      ctx.arc(cx, cy, (65 + re * 340) * scaleBase, 0, Math.PI * 2);
      ctx.stroke();
      ctx.strokeStyle = 'rgba(255, 190, 198, ' + ((1 - ripP) * 0.35).toFixed(3) + ')';
      ctx.lineWidth = (1 - ripP) * 5 * scaleBase;
      ctx.beginPath();
      ctx.arc(cx, cy, (40 + re * 250) * scaleBase, 0, Math.PI * 2);
      ctx.stroke();
      ctx.restore();
    }

    // 3. Living 3D Extruded Logo (seamless entrance into continuous silky 3D orbit)
    var introP = clamp((t - 340) / 960, 0, 1);
    if (introP > 0) {
      var eBack = easeOutBackSoft(introP);
      var eQuart = easeOutQuart(introP);
      var liveT = t * 0.001;
      var orbitBlend = smoothstep((t - 400) / 1100);

      // Soft breathing molten crimson halo behind the 3D logo
      var haloR = (260 + Math.sin(liveT * 2.0) * 18) * scaleBase;
      var hg = ctx.createRadialGradient(cx, cy, 20 * scaleBase, cx, cy, haloR);
      hg.addColorStop(0, 'rgba(252, 28, 48, ' + (0.30 * eQuart).toFixed(3) + ')');
      hg.addColorStop(1, 'rgba(252, 28, 48, 0)');
      ctx.fillStyle = hg;
      ctx.beginPath();
      ctx.arc(cx, cy, haloR, 0, Math.PI * 2);
      ctx.fill();

      var baseRX =  0.22 + Math.sin(liveT * 1.25) * 0.12 * orbitBlend - mouseY * 0.16;
      var baseRY = -0.32 + Math.cos(liveT * 1.00) * 0.17 * orbitBlend + mouseX * 0.22;
      var baseRZ = -0.20 + Math.sin(liveT * 0.80) * 0.045 * orbitBlend;

      var rx = (1 - eQuart) * 0.46 + baseRX;
      var ry = (1 - eQuart) * -0.82 + baseRY;
      var rz = (1 - eQuart) * -0.34 + baseRZ;
      var scale = scaleBase * (0.36 + 0.64 * eBack);
      var shinePhase = ((t - 1020) % 2200) / 820;

      // Orbiting glossy liquid droplets
      if (t > 850) {
        ctx.save();
        ctx.globalAlpha = smoothstep((t - 850) / 550) * 0.90;
        for (var oi = 0; oi < orbitDrops.length; oi++) {
          var od = orbitDrops[oi];
          var ang = od.a + liveT * od.sp;
          drawGlossyDroplet(cx + Math.cos(ang) * od.rx * scaleBase, cy + Math.sin(ang) * od.ry * scaleBase, od.r * scaleBase, 1);
        }
        ctx.restore();
      }

      ctx.save();
      ctx.globalAlpha = smoothstep(introP * 1.8);
      drawExtrudedShape(C_POLY, 78, rx, ry, rz, cx, cy, scale, [0, 0, 0], shinePhase, C_HIGHLIGHT);

      // Floating 3D cube glides smoothly off the C's tip with a pinched gooey liquid bridge
      var dotP = clamp((t - 580) / 760, 0, 1);
      if (dotP > 0) {
        var dBack = easeOutBackSoft(dotP);
        if (dotP < 0.72) {
          var neckAlpha = 1 - smoothstep((dotP - 0.36) / 0.36);
          var pA = project(rotate3D(135 + CX_OFF, -110 + CY_OFF, 10, rx, ry, rz), cx, cy, scale);
          var pB = project(rotate3D(135 + dBack * 112 + CX_OFF, -110 + dBack * 28 + CY_OFF, 10, rx, ry, rz), cx, cy, scale);
          ctx.save();
          ctx.globalAlpha = neckAlpha * 0.94;
          ctx.strokeStyle = '#fc1c30';
          ctx.lineWidth = (1 - dotP * 0.85) * 30 * scale;
          ctx.lineCap = 'round';
          ctx.beginPath();
          ctx.moveTo(pA[0], pA[1]);
          ctx.lineTo(pB[0], pB[1]);
          ctx.stroke();
          ctx.restore();
        }

        var dotBobX = Math.sin(liveT * 1.55 + 1.1) * 7 * orbitBlend;
        var dotBobY = Math.cos(liveT * 1.85) * 10 * orbitBlend;
        var dotBobZ = Math.sin(liveT * 1.40) * 12 * orbitBlend;
        var splitX = (1 - dBack) * -108 + dotBobX;
        var splitY = (1 - dBack) *  -14 + dotBobY;
        drawExtrudedShape(
          DOT_POLY, 72,
          rx + Math.sin(liveT * 1.6) * 0.07 * orbitBlend,
          ry + Math.cos(liveT * 1.3) * 0.07 * orbitBlend,
          rz + Math.sin(liveT * 1.1) * 0.05 * orbitBlend,
          cx, cy, scale * (0.48 + 0.52 * smoothstep(dotP * 1.4)),
          [splitX, splitY, dotBobZ],
          shinePhase - 0.12, null
        );
      }
      ctx.restore();
    }
  }

  function frame(now) {
    if (!start) start = now;
    var t = now - start;
    var tSec = t * 0.001;

    mouseX += (targetMX - mouseX) * 0.07;
    mouseY += (targetMY - mouseY) * 0.07;

    ctx.clearRect(0, 0, W, H);

    var wp = clamp((t - WAVE_START) / WAVE_DUR, 0, 1);

    if (wp <= 0) {
      drawFluidBackdrop(tSec);
      drawLogoAndLiquidFX(t, tSec);
    } else {
      // Silky quintic S-curve wave rise with soft final feather
      var we = easeInOutQuint(wp);
      var waveEnv = Math.sin(wp * Math.PI);
      var amp = waveEnv * Math.min(108, H * 0.15) + 18;
      var baseY = H + amp * 1.8 - we * (H + amp * 4.8);
      var exitFade = wp > 0.86 ? (1 - smoothstep((wp - 0.86) / 0.14)) : 1;

      ctx.save();
      ctx.globalAlpha = exitFade;

      // Layer 1: Deep obsidian-crimson trailing wave lip
      ctx.save();
      buildLiquidClipPath(baseY + 46, amp * 1.22, tSec, 1.5);
      ctx.fillStyle = '#360208';
      ctx.fill();
      ctx.restore();

      // Layer 2: Translucent molten crimson mid-wave lip
      ctx.save();
      buildLiquidClipPath(baseY + 20, amp * 1.08, tSec, 0.75);
      ctx.fillStyle = 'rgba(215, 16, 36, 0.74)';
      ctx.fill();
      ctx.restore();

      // Layer 3: Live WebGL fluid + live orbiting 3D logo clipped by the primary wave
      ctx.save();
      buildLiquidClipPath(baseY, amp, tSec, 0);
      ctx.clip();
      drawFluidBackdrop(tSec);
      drawLogoAndLiquidFX(t, tSec);
      ctx.restore();

      // Connected stretchy stalactite drips + pinched-off falling beads along the wave edge
      ctx.save();
      for (var d = 0; d < tendrils.length; d++) {
        var tr = tendrils[d];
        var wx = tr.u * W;
        var wy = waveY(tr.u, baseY, amp, tSec, 0);
        if (wy > -140 && wy < H + 80) {
          var stretchLen = tr.len * waveEnv;
          drawTendril(wx, wy, tr.w, stretchLen, wp);
          if (wp > tr.detach) {
            var fallT = (wp - tr.detach) / (1 - tr.detach);
            var dropY = wy + stretchLen + fallT * fallT * 200;
            ctx.globalAlpha = exitFade * clamp((1 - fallT) * 1.3, 0, 0.90);
            drawGlossyDroplet(wx, dropY, tr.r, 1.4 + fallT * 0.65);
            ctx.globalAlpha = exitFade;
          }
        }
      }

      // Glossy specular liquid highlight rim along the primary wave edge
      ctx.beginPath();
      for (var i = 0; i <= 56; i++) {
        var u = i / 56;
        var y = waveY(u, baseY, amp, tSec, 0);
        if (i === 0) ctx.moveTo(0, y); else ctx.lineTo(u * W, y);
      }
      ctx.strokeStyle = 'rgba(255, 86, 102, 0.88)';
      ctx.lineWidth = 6;
      ctx.shadowColor = 'rgba(252, 28, 48, 0.72)';
      ctx.shadowBlur = 18;
      ctx.stroke();
      ctx.restore();

      ctx.restore();

      if (wp >= 1) {
        done();
        return;
      }
    }

    raf = requestAnimationFrame(frame);
  }

  try {
    if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      resize();
      drawFluidBackdrop(1.2);
      drawLogoAndLiquidFX(1800, 1.8);
      doneTimer = setTimeout(done, 1100);
    } else {
      resize();
      addEventListener('resize', resize);
      addEventListener('mousemove', onMove, { passive: true });
      addEventListener('touchmove', onMove, { passive: true });
      // Five seconds is a long time to hold someone: any tap cuts the intro.
      root.addEventListener('pointerdown', done);
      raf = requestAnimationFrame(frame);
    }
  } catch (e) {
    done();
  }

  // Returned so an unmount can tear the intro down mid-flight.
  return done;
}


export default function LiquidIntro() {
  useEffect(() => {
    // A leftover overlay means an earlier effect is still on screen.
    if (document.querySelector("[data-liquid-intro]")) return;

    const root = document.createElement("div");
    root.setAttribute("aria-hidden", "true");
    root.setAttribute("data-liquid-intro", "");
    root.style.cssText =
      "position:fixed;inset:0;z-index:2147483647;touch-action:none;pointer-events:auto";
    const canvas = document.createElement("canvas");
    canvas.style.cssText = "display:block;width:100%;height:100%";
    root.appendChild(canvas);
    document.body.appendChild(root);

    // The hero card waits on this before it mounts, so its drop-in is not
    // spent behind the overlay.
    const stop = runLiquidIntro(root, () => {
      window.dispatchEvent(new Event("liquid-intro:done"));
    });

    return () => {
      stop();
      root.remove();
    };
  }, []);

  return null;
}
