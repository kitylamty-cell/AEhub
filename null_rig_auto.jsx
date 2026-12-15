// AutoNull Rig v1.5 — Instant Master Null Controller
(function () {
  app.beginUndoGroup("AutoNull Rig");
  var comp = app.project.activeItem;
  if (!comp || !(comp instanceof CompItem)) {
    alert("Откройте активную композицию.");
    return;
  }
  var sel = comp.selectedLayers;
  if (!sel.length) {
    alert("Выберите слои для привязки к Null-объекту.");
    return;
  }
  var ctrl = comp.layers.addNull();
  ctrl.name = "CTRL_Master_Null";
  for (var i = 0; i < sel.length; i++) {
    if (sel[i] !== ctrl) {
      sel[i].parent = ctrl;
    }
  }
  app.endUndoGroup();
  alert("Слои привязаны к CTRL_Master_Null!");
})();
