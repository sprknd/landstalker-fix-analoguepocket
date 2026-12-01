/* In-browser BPS patcher. The ROM never leaves your computer. */
(function () {
  "use strict";

  var BASE_CRC = 0xE6540237;   // Landstalker - Koutei no Zaihou (J-K v20130927).md
  var JAPAN_CRC = 0x60D4CEDB;  // untouched Japanese ROM
  var PATCHES = {
    alt: {
      name: "Landstalker - Koutei no Zaihou (J-K Fixed AltControls v1.3).md",
      crc: 0x5DD26D8D,
      b64: "QlBTMQB/FoAAfxaAgJCJAAXkFIuF51NsGYCVTvkAH/s6TIGVTvkAH/vKfIClTvkAH/vuTnFOcRSAlU75AB/8QPSVTvkAH/yEPJmVAQxgAASylIUGNLSFAwQEgJUEdmAAAMiUhQLUtIUF5Bxeop1OcU5xTnFOcRSAnU5xTnFOcU5x1J1OcU5xTnFOcUw6hYEM2IEMmJEAATAEhESqmQYAQgAHAAR0go0AAAAAjBmAAAAAAAAAAAD/wAAAAAAAAAAAAAAAAAAAAAAAADAAMAAwADAAMAAwQDpSgn2MQkESAML8CABB+QAgADHQwU51YQD/7EJBPjwD/tIQVEhRz//6shBOdWEA/9Y+PAP/QhBUSFHP//pOdUDnRvwnABP8AAEAoTDxQfkAIAARQ/kAABVcfgkQGbAQZgAALlRIUc//9EIAYQAAEmEAAA5hAAAKYQAABmAAAEZhAP+WZwAABmEA/6RSAE51QfkAIAARQ/kAABVcfgkQmVRIUc//+kIAYQD/hBA8AAFhAP98EDwAAmEA/3QQPAADYQD/bBP8AAAAoTDxRt9OdUDnRvwnABP8AAEAoTDxEDkA/wAQYQD/SBP8AAAAoTDxRt9OdUDnRvwnABP8AAEAoTDxSOfB4BA5AP8AEGEA/vhD+QAAFiIkWbX8AAAAAGcAABA+GRCaVEhRz//6YAD/6GEA/uYQgUzfB4MT/AAAAKEw8UbfTnVA50b8JwAT/AABAKEw8RA5AP8AEGEA/qpD+QAAFiIkWbX8AAAAAGcAABA+GRTQVEhRz//6YAD/6BP8AAAAoTDxRt9OdUDnRvwnABP8AAEAoTDxSKdAAGEA/mgiSEyfAAFhAP5ePjwD/xAREIBUSFRJUc//9hP8AAAAoTDxRt9OdTyYtf//////////////////BH+hDYBKR28e4k9CgBAa70jjSBAaSOcBIE65AAIufEzfBIBRz//mTnVslb0AAAAAAAAAAAAAAAAAAAAAPIa9AAAAAAAAAAAAAAAAAAAAADyGvQAAAAAAAAAAAAAAAAAAAAA8ho0AAAAAjP0AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFxNuzcCVOaNbdJdINqIRg=="
    },
    vanilla: {
      name: "Landstalker - Koutei no Zaihou (J-K Fixed v1.3).md",
      crc: 0xCA7E0C15,
      b64: "QlBTMQB/FoAAfxaAgJCJAAXkFIuFzp9sGYCVTvkAH/s6TIGVTvkAH/vKfIClTvkAH/vuTnFOcRSAlU75AB/8QPSVTvkAH/yEVHuinU5xTnFOcU5xFICdTnFOcU5xTnHUnU5xTnFOcU5xTDqFgQzYgQyYkQABMASERKqZBgBCAAcABHSCjQAAAACMGYAAAAAAAAAAAP/AAAAAAAAAAAAAAAAAAAAAAAAAMAAwADAAMAAwADBAOlKCfYxCQRIAwvwIAEH5ACAAMdDBTnVhAP/sQkE+PAP+0hBUSFHP//qyEE51YQD/1j48A/9CEFRIUc//+k51QOdG/CcAE/wAAQChMPFB+QAgABFD+QAAFVx+CRAZsBBmAAAuVEhRz//0QgBhAAASYQAADmEAAAphAAAGYAAARmEA/5ZnAAAGYQD/pFIATnVB+QAgABFD+QAAFVx+CRCZVEhRz//6QgBhAP+EEDwAAWEA/3wQPAACYQD/dBA8AANhAP9sE/wAAAChMPFG3051QOdG/CcAE/wAAQChMPEQOQD/ABBhAP9IE/wAAAChMPFG3051QOdG/CcAE/wAAQChMPFI58HgEDkA/wAQYQD++EP5AAAWIiRZtfwAAAAAZwAAED4ZEJpUSFHP//pgAP/oYQD+5hCBTN8HgxP8AAAAoTDxRt9OdUDnRvwnABP8AAEAoTDxEDkA/wAQYQD+qkP5AAAWIiRZtfwAAAAAZwAAED4ZFNBUSFHP//pgAP/oE/wAAAChMPFG3051QOdG/CcAE/wAAQChMPFIp0AAYQD+aCJITJ8AAWEA/l4+PAP/EBEQgFRIVElRz//2E/wAAAChMPFG3051PJi1//////////////////8Ef6ENgEpHbx7iT0KAEBrvSONIEBpI5wEgTrkAAi58TN8EgFHP/+ZOdWyVvQAAAAAAAAAAAAAAAAAAAAA8hr0AAAAAAAAAAAAAAAAAAAAAPIa9AAAAAAAAAAAAAAAAAAAAADyGjQAAAACM/QAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAXE27NwJU5hUMfsot2ABh"
    }
  };

  var CRC_TABLE = (function () {
    var t = new Uint32Array(256);
    for (var n = 0; n < 256; n++) {
      var c = n;
      for (var k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1;
      t[n] = c >>> 0;
    }
    return t;
  })();

  function crc32(u8, end) {
    var c = 0xFFFFFFFF, n = end === undefined ? u8.length : end;
    for (var i = 0; i < n; i++) c = CRC_TABLE[(c ^ u8[i]) & 0xFF] ^ (c >>> 8);
    return (c ^ 0xFFFFFFFF) >>> 0;
  }

  function hex(n) { return ("00000000" + n.toString(16).toUpperCase()).slice(-8); }

  function u32le(u8, p) { return (u8[p] | (u8[p + 1] << 8) | (u8[p + 2] << 16) | (u8[p + 3] << 24)) >>> 0; }

  function b64ToBytes(s) {
    var bin = atob(s), u8 = new Uint8Array(bin.length);
    for (var i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
    return u8;
  }

  function applyBPS(src, patch) {
    var pos = 4;
    function dec() {
      var data = 0, shift = 1;
      for (;;) {
        var x = patch[pos++];
        data += (x & 0x7F) * shift;
        if (x & 0x80) return data;
        shift *= 128;
        data += shift;
      }
    }
    if (String.fromCharCode(patch[0], patch[1], patch[2], patch[3]) !== "BPS1") throw new Error("BPS 패치 파일이 아닙니다.");
    if (crc32(patch, patch.length - 4) !== u32le(patch, patch.length - 4)) throw new Error("패치 데이터가 손상되었습니다.");
    if (crc32(src) !== u32le(patch, patch.length - 12)) throw new Error("베이스 롬이 일치하지 않습니다.");
    dec(); // source size
    var out = new Uint8Array(dec());
    var meta = dec(); pos += meta; // skip metadata
    var o = 0, srcRel = 0, dstRel = 0, end = patch.length - 12;
    while (pos < end) {
      var d = dec(), cmd = d & 3, len = Math.floor(d / 4) + 1, off;
      if (cmd === 0) { out.set(src.subarray(o, o + len), o); o += len; }
      else if (cmd === 1) { out.set(patch.subarray(pos, pos + len), o); pos += len; o += len; }
      else {
        off = dec(); off = (off & 1 ? -1 : 1) * Math.floor(off / 2);
        if (cmd === 2) { srcRel += off; out.set(src.subarray(srcRel, srcRel + len), o); srcRel += len; o += len; }
        else { dstRel += off; while (len--) out[o++] = out[dstRel++]; }
      }
    }
    if (crc32(out) !== u32le(patch, patch.length - 8)) throw new Error("결과 CRC가 일치하지 않습니다.");
    return out;
  }

  // expose for testing (node / console)
  if (typeof module !== "undefined") { module.exports = { applyBPS: applyBPS, crc32: crc32, b64ToBytes: b64ToBytes, PATCHES: PATCHES }; return; }

  var drop = document.getElementById("drop");
  var input = document.getElementById("romfile");
  var status = document.getElementById("romstatus");
  var btn = document.getElementById("patchbtn");
  var result = document.getElementById("patchresult");
  var rom = null;

  function setStatus(el, msg, cls) { el.textContent = msg; el.className = "status " + (cls || ""); }

  function loadFile(file) {
    if (!file) return;
    rom = null; btn.disabled = true; setStatus(result, "");
    setStatus(status, "읽는 중… " + file.name);
    var reader = new FileReader();
    reader.onload = function () {
      var u8 = new Uint8Array(reader.result), c = crc32(u8);
      if (c === BASE_CRC) {
        rom = u8; btn.disabled = false;
        setStatus(status, "✔ 확인 완료: 2013 한글 패치 롬 (CRC32 " + hex(c) + ")", "ok");
      } else if (c === JAPAN_CRC) {
        setStatus(status, "✘ 일본판 원본 롬입니다 (CRC32 " + hex(c) + "). 먼저 2013년 한글 패치(v20130927)를 적용한 롬이 필요합니다.", "err");
      } else if (c === PATCHES.alt.crc || c === PATCHES.vanilla.crc) {
        setStatus(status, "이미 v1.3 패치가 적용된 롬입니다 (CRC32 " + hex(c) + "). 그대로 사용하시면 됩니다.", "ok");
      } else {
        setStatus(status, "✘ 지원하지 않는 롬입니다 (CRC32 " + hex(c) + ", " + u8.length.toLocaleString() + " bytes). 필요한 CRC32: " + hex(BASE_CRC), "err");
      }
    };
    reader.onerror = function () { setStatus(status, "파일을 읽을 수 없습니다.", "err"); };
    reader.readAsArrayBuffer(file);
  }

  input.addEventListener("change", function () { loadFile(input.files[0]); });
  ["dragenter", "dragover"].forEach(function (ev) {
    drop.addEventListener(ev, function (e) { e.preventDefault(); drop.classList.add("over"); });
  });
  ["dragleave", "drop"].forEach(function (ev) {
    drop.addEventListener(ev, function (e) { e.preventDefault(); drop.classList.remove("over"); });
  });
  drop.addEventListener("drop", function (e) { loadFile(e.dataTransfer.files[0]); });

  btn.addEventListener("click", function () {
    if (!rom) return;
    var key = document.querySelector('input[name="variant"]:checked').value, p = PATCHES[key];
    try {
      var out = applyBPS(rom, b64ToBytes(p.b64));
      var url = URL.createObjectURL(new Blob([out], { type: "application/octet-stream" }));
      var a = document.createElement("a");
      a.href = url; a.download = p.name;
      document.body.appendChild(a); a.click(); a.remove();
      setTimeout(function () { URL.revokeObjectURL(url); }, 4000);
      setStatus(result, "✔ 완성! " + p.name + " (CRC32 " + hex(crc32(out)) + ") 다운로드를 시작했습니다.", "ok");
    } catch (err) {
      setStatus(result, "✘ " + err.message, "err");
    }
  });
})();
