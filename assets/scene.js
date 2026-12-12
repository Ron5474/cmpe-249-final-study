// A toy street scanned by a toy LiDAR, shared by the representation and task demos.
// Axes: x forward, y left, z up, in metres. The sensor sits at (0, 0, 1.8).
// Scene.points: [{x, y, z, r, ai, ei, c, id}]  c = class key, id = instance number (0 for stuff).
// ai is the azimuth column: the beam points at (Scene.az0 + ai * Scene.azStep) degrees.
(function () {
  "use strict";
  var SENSOR_H = 1.8, MAX_R = 42;
  var AZ0 = -75, AZ1 = 75, AZ_STEP = 1;     // degrees, 151 columns
  var EL0 = -24, EL1 = 7, BEAMS = 32;       // degrees, 32 rows

  var CLASSES = {
    road: { name: "road", color: "#8d8d86", thing: false },
    bld:  { name: "building", color: "#b98d4a", thing: false },
    veg:  { name: "vegetation", color: "#4f9a55", thing: false },
    car:  { name: "car", color: "#3f7fd0", thing: true },
    ped:  { name: "pedestrian", color: "#d8473a", thing: true }
  };
  // box: [xmin, xmax, ymin, ymax, zmin, zmax]
  var OBJECTS = [
    // Car, building and hedge edges sit on whole metres, and the pedestrian sits inside one
    // 1 m cell, so in the 1 m occupancy grid no cell is half object and half road.
    { c: "car", id: 1, b: [10, 14, 2, 4, 0, 1.5] },
    { c: "car", id: 2, b: [24, 28, -3, -1, 0, 1.5] },
    { c: "ped", id: 1, b: [7.2, 7.8, -3.8, -3.2, 0, 1.75] },
    { c: "bld", id: 0, b: [4, 36, 9, 12, 0, 7] },
    { c: "veg", id: 0, b: [6, 32, -10, -8, 0, 1.6] }
  ];

  function hitBox(o, d, b) {
    var tmin = 0, tmax = Infinity;
    for (var k = 0; k < 3; k++) {
      var lo = b[2 * k], hi = b[2 * k + 1];
      if (Math.abs(d[k]) < 1e-9) { if (o[k] < lo || o[k] > hi) return null; continue; }
      var t1 = (lo - o[k]) / d[k], t2 = (hi - o[k]) / d[k];
      if (t1 > t2) { var s = t1; t1 = t2; t2 = s; }
      if (t1 > tmin) tmin = t1;
      if (t2 < tmax) tmax = t2;
      if (tmin > tmax) return null;
    }
    return tmin > 0 ? tmin : null;
  }

  var points = [];
  var W = Math.round((AZ1 - AZ0) / AZ_STEP) + 1;
  var origin = [0, 0, SENSOR_H];
  for (var ei = 0; ei < BEAMS; ei++) {
    var el = (EL0 + (EL1 - EL0) * ei / (BEAMS - 1)) * Math.PI / 180;
    for (var ai = 0; ai < W; ai++) {
      var az = (AZ0 + ai * AZ_STEP) * Math.PI / 180;
      var d = [Math.cos(el) * Math.cos(az), Math.cos(el) * Math.sin(az), Math.sin(el)];
      var best = MAX_R, cls = null, inst = 0;
      if (d[2] < 0) { var tg = -SENSOR_H / d[2]; if (tg < best) { best = tg; cls = "road"; inst = 0; } }
      for (var j = 0; j < OBJECTS.length; j++) {
        var t = hitBox(origin, d, OBJECTS[j].b);
        if (t !== null && t < best) { best = t; cls = OBJECTS[j].c; inst = OBJECTS[j].id; }
      }
      if (cls) {
        points.push({
          x: d[0] * best, y: d[1] * best, z: Math.max(0, SENSOR_H + d[2] * best),
          r: best, ai: ai, ei: ei, c: cls, id: inst
        });
      }
    }
  }

  // Top view: x runs left to right, +y is up. World window x in [0, 38], y in [-14, 14].
  var VIEW = { x0: 0, x1: 38, y0: -14, y1: 14 };
  function topView(w, h) {
    var s = Math.min(w / (VIEW.x1 - VIEW.x0), h / (VIEW.y1 - VIEW.y0));
    var ox = (w - s * (VIEW.x1 - VIEW.x0)) / 2, oy = (h - s * (VIEW.y1 - VIEW.y0)) / 2;
    return {
      s: s,
      X: function (x) { return ox + (x - VIEW.x0) * s; },
      Y: function (y) { return oy + (VIEW.y1 - y) * s; }
    };
  }
  function drawSensor(ctx, tv, color) {
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.moveTo(tv.X(0), tv.Y(-0.9)); ctx.lineTo(tv.X(1.6), tv.Y(0)); ctx.lineTo(tv.X(0), tv.Y(0.9));
    ctx.closePath(); ctx.fill();
  }

  window.Scene = {
    points: points, classes: CLASSES, objects: OBJECTS, view: VIEW,
    W: W, H: BEAMS, maxR: MAX_R, sensorH: SENSOR_H, az0: AZ0, azStep: AZ_STEP,
    topView: topView, drawSensor: drawSensor
  };
})();
