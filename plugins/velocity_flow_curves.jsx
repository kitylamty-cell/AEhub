// VelocityFlow Curves v3.0 — One-Click Graph Editor Easing
(function () {
  app.beginUndoGroup("VelocityFlow Curves");
  var comp = app.project.activeItem;
  if (!comp || !(comp instanceof CompItem)) {
    alert("Откройте композицию и выделите ключевые кадры.");
    return;
  }
  var props = comp.selectedProperties;
  var ease = new KeyframeEase(0, 82);
  for (var i = 0; i < props.length; i++) {
    var p = props[i];
    if (p.canVaryOverTime && p.selectedKeys.length > 0) {
      for (var k = 0; k < p.selectedKeys.length; k++) {
        p.setTemporalEaseAtKey(p.selectedKeys[k], [ease], [ease]);
      }
    }
  }
  app.endUndoGroup();
  alert("Кривые VelocityFlow применены!");
})();
