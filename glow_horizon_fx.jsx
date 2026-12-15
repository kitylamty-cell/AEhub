// GlowHorizon FX v1.8 — Multi-Pass Optical Glow Stack
(function () {
  app.beginUndoGroup("GlowHorizon FX");
  var comp = app.project.activeItem;
  if (!comp || !(comp instanceof CompItem)) {
    alert("Откройте композицию в After Effects.");
    return;
  }
  var sel = comp.selectedLayers;
  if (!sel.length) {
    alert("Выделите слой для добавления свечения.");
    return;
  }
  var radii = [15, 65, 180];
  var intensities = [1.2, 0.7, 0.35];
  for (var i = 0; i < sel.length; i++) {
    for (var j = 0; j < radii.length; j++) {
      var g = sel[i].Effects.addProperty("ADBE Glo2");
      g.name = "Optical Glow Pass " + (j + 1);
      g.property("ADBE Glo2-0002").setValue(60);
      g.property("ADBE Glo2-0003").setValue(radii[j]);
      g.property("ADBE Glo2-0004").setValue(intensities[j]);
    }
  }
  app.endUndoGroup();
  alert("GlowHorizon FX применён!");
})();
