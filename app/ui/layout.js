// Tinh vi tri anh tren tung man hinh. Dung chung cho giao dien va hinh nen dong.
// Moi anh/video nho can chinh rieng: st.align[itemId] = { fit, mons: { monId: {zoom, ox, oy} } }
// Trinh chieu: st.groups[g] = { wp, fit, slide: true, list: [anh tinh...], llist: [hinh dong...] }
// Hinh dang dat (wp) la anh tinh -> chieu list; la hinh dong -> chieu llist. st.slide = so thu tu (hoac ham(set, lib))
var LAYOUT = (function () {
  function dims(m) {
    var a = m.pw / m.ph, h = m.inch / Math.sqrt(1 + a * a);
    return { w: a * h, h: h };
  }
  function mode(set, lib) {
    var w = set && lib[set.wp];
    return w && w.kind === 'live' ? 'live' : 'static';
  }
  function listKey(kind) { return kind === 'live' ? 'llist' : 'list'; }
  function groupList(set, lib) {
    if (!set || !set.slide) return [];
    var k = mode(set, lib);
    return (set[listKey(k)] || []).filter(function (id) { return lib[id] && lib[id].kind === k; });
  }
  function current(set, lib, slide) {
    var list = groupList(set, lib);
    if (typeof slide === 'function') slide = slide(set, lib);
    if (list.length && slide !== undefined && slide !== null) {
      var n = list.length, i = ((slide % n) + n) % n;
      return lib[list[i]];
    }
    return lib[(set || {}).wp] || (list.length ? lib[list[0]] : null);
  }
  function adj(st, item, m) {
    var a = item && (st.align || {})[item.id], ma = a && a.mons && a.mons[m.id];
    return ma || { zoom: 100, ox: 0, oy: 0 }; // hinh moi: vua khung, sat mep tren
  }
  function fitOf(st, item, set) {
    var a = item && (st.align || {})[item.id];
    return (a && a.fit) || (set && set.fit) || 'cover';
  }
  // Tra ve { D: kich thuoc that (inch) tung man, out: vi tri anh tung man }
  function place(st) {
    var lib = {}, D = {}, groups = {}, out = {};
    st.library.forEach(function (i) { lib[i.id] = i; });
    st.monitors.forEach(function (m) {
      D[m.id] = dims(m);
      (groups[m.g] = groups[m.g] || []).push(m);
    });
    Object.keys(groups).forEach(function (g) {
      var ms = groups[g], set = st.groups[g] || {}, item = current(set, lib, st.slide);
      var list = groupList(set, lib);
      var ids = ms.map(function (m) { return m.num; });
      if (!item) { ms.forEach(function (m) { out[m.id] = { item: null, list: list, n: ms.length, ids: ids, adj: adj(st, null, m) }; }); return; }
      var rx = Infinity, ry = Infinity, R = -Infinity, B = -Infinity;
      ms.forEach(function (m) {
        rx = Math.min(rx, m.x); ry = Math.min(ry, m.y);
        R = Math.max(R, m.x + D[m.id].w); B = Math.max(B, m.y + D[m.id].h);
      });
      var W = R - rx, H = B - ry, a = item.ratio || 16 / 9, w, h, fit = fitOf(st, item, set);
      if (fit === 'cover') { if (W / H > a) { w = W; h = W / a; } else { h = H; w = H * a; } }
      else if (fit === 'contain') { if (W / H > a) { h = H; w = H * a; } else { w = W; h = W / a; } }
      else { w = W; h = H; }
      // Mac dinh: mep tren cua hinh trung mep tren man hinh, can giua theo chieu ngang
      var gx = rx + (W - w) / 2, gy = ry;
      ms.forEach(function (m) {
        var d = D[m.id], ma = adj(st, item, m), z = (ma.zoom || 100) / 100;
        var cx = m.x + d.w / 2, cy = m.y + d.h / 2;
        var ix = cx + (gx - cx) * z + (ma.ox || 0) / 100 * d.w;
        var iy = cy + (gy - cy) * z + (ma.oy || 0) / 100 * d.h;
        var inch = { x: ix - m.x, y: iy - m.y, w: w * z, h: h * z };
        var s = m.pw / d.w;
        out[m.id] = { item: item, list: list, fit: fit, adj: ma, n: ms.length, ids: ids, inch: inch,
          px: { x: inch.x * s, y: inch.y * s, w: inch.w * s, h: inch.h * s } };
      });
    });
    return { D: D, out: out };
  }
  return { mode: mode, listKey: listKey, dims: dims, place: place, current: current, groupList: groupList };
})();
