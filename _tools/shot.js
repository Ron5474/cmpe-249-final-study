// Injected by shot.sh into a scratch copy of a page. The query string is a comma-separated list:
//   all                 open every layer (handled by guide.js)
//   <value>             click the .seg button with that data-v, or the element with that id
//   only=<selector>     show just that block, at the page's normal column width
window.addEventListener("load", function () {
  decodeURIComponent(location.search.slice(1)).split(",").forEach(function (v) {
    var m = /^only=(.+)$/.exec(v);
    if (m) {
      var t = document.querySelector(m[1]), main = document.querySelector("main");
      if (t && main) {
        var wrap = document.createElement("main");
        wrap.appendChild(t);
        document.body.insertBefore(wrap, main);
        main.style.display = "none";
        window.dispatchEvent(new Event("resize"));
      }
      return;
    }
    var b = document.querySelector('.seg button[data-v="' + v + '"]') || (v && /^[a-z][\w-]*$/i.test(v) ? document.getElementById(v) : null);
    if (b && b.click) b.click();
  });
});
