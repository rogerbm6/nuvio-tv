/*
 * Philips Titan OS browser shim for Nuvio.
 * The TV browser turns the arrow keys into a mouse pointer, but number keys
 * still arrive as real key events. Map the numeric keypad to a D-pad:
 *   2 = up, 8 = down, 4 = left, 6 = right, 5 = OK, 0 = back
 * Also keeps the remote's Back key inside the page and enters fullscreen
 * on the first OK/click.
 */
(function () {
  "use strict";

  var MAP = {
    50: { key: "ArrowUp", code: "ArrowUp", keyCode: 38 },
    56: { key: "ArrowDown", code: "ArrowDown", keyCode: 40 },
    52: { key: "ArrowLeft", code: "ArrowLeft", keyCode: 37 },
    54: { key: "ArrowRight", code: "ArrowRight", keyCode: 39 },
    53: { key: "Enter", code: "Enter", keyCode: 13 },
    48: { key: "Escape", code: "Escape", keyCode: 27 }
  };
  var SHIM_FLAG = "__nuvioTitanShim";

  function isEditable(el) {
    if (!el) return false;
    var tag = String(el.tagName || "").toUpperCase();
    return el.isContentEditable || tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT";
  }

  function makeEvent(type, spec) {
    var ev = new KeyboardEvent(type, {
      key: spec.key,
      code: spec.code,
      keyCode: spec.keyCode,
      which: spec.keyCode,
      bubbles: true,
      cancelable: true
    });
    // Older Chromium ignores keyCode/which in the init dictionary.
    if (ev.keyCode !== spec.keyCode) {
      try {
        Object.defineProperty(ev, "keyCode", { get: function () { return spec.keyCode; } });
        Object.defineProperty(ev, "which", { get: function () { return spec.keyCode; } });
      } catch (_) {}
    }
    ev[SHIM_FLAG] = true;
    return ev;
  }

  function translate(event) {
    if (event[SHIM_FLAG]) return;
    var spec = MAP[event.keyCode];
    if (!spec || isEditable(event.target)) return;
    event.preventDefault();
    event.stopImmediatePropagation();
    var target = document.activeElement || document.body || document.documentElement;
    target.dispatchEvent(makeEvent(event.type, spec));
  }

  // Registered before Nuvio loads, so this capture listener runs first.
  window.addEventListener("keydown", translate, true);
  window.addEventListener("keyup", translate, true);

  // The TV browser also treats Back as "history back" and leaves the page.
  // Keep a spare history entry so Back stays inside Nuvio.
  try {
    history.pushState({ nuvioTitanTrap: true }, "");
    window.addEventListener("popstate", function () {
      history.pushState({ nuvioTitanTrap: true }, "");
    });
  } catch (_) {}

  // Fullscreen needs a user gesture: use the first OK/click.
  function goFullscreen() {
    var el = document.documentElement;
    var req = el.requestFullscreen || el.webkitRequestFullscreen;
    if (!document.fullscreenElement && req) {
      try {
        var p = req.call(el);
        if (p && p.catch) p.catch(function () {});
      } catch (_) {}
    }
  }
  window.addEventListener("click", goFullscreen, { capture: true, once: true });
})();
