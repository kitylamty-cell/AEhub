// StarrShake Pro v2.4 — Procedural Camera Shake for Adobe After Effects
(function () {
  app.beginUndoGroup("StarrShake Pro");
  var comp = app.project.activeItem;
  if (!comp || !(comp instanceof CompItem)) {
    alert("Откройте композицию и выберите слой.");
    return;
  }
  var sel = comp.selectedLayers;
  if (!sel.length) {
    alert("Выберите хотя бы один слой.");
    return;
  }
  for (var i = 0; i < sel.length; i++) {
    var f = sel[i].Effects.addProperty("ADBE Slider Control");
    f.name = "Shake Frequency";
    f.property(1).setValue(8);

    var a = sel[i].Effects.addProperty("ADBE Slider Control");
    a.name = "Shake Amplitude";
    a.property(1).setValue(24);

    sel[i].transform.position.expression =
      "wiggle(effect('Shake Frequency')('Slider'), effect('Shake Amplitude')('Slider'));";
  }
  app.endUndoGroup();
  alert("StarrShake Pro успешно применён!");
})();
