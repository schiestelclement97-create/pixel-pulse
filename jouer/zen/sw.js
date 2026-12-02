// Zen Games : cache local pour jouer hors ligne (corrige le 404 de l'ancien enregistrement)
var V="zen-v1";
var CORE=["./","index.html","manifest.webmanifest","icon-192.png",
"fonts/zen-maru-gothic-latin-400-normal.woff2","fonts/zen-maru-gothic-latin-500-normal.woff2","fonts/zen-maru-gothic-latin-700-normal.woff2"];
self.addEventListener("install",function(e){e.waitUntil(caches.open(V).then(function(c){return c.addAll(CORE)}).then(function(){return self.skipWaiting()}))});
self.addEventListener("activate",function(e){e.waitUntil(caches.keys().then(function(k){return Promise.all(k.filter(function(x){return x.indexOf("zen-")===0&&x!==V}).map(function(x){return caches.delete(x)}))}).then(function(){return self.clients.claim()}))});
function put(r,res){if(res&&res.ok&&res.type==="basic"){var cp=res.clone();caches.open(V).then(function(c){c.put(r,cp)})}return res}
self.addEventListener("fetch",function(e){
  var r=e.request;if(r.method!=="GET")return;
  var u=new URL(r.url);if(u.origin!==location.origin)return;
  if(r.mode==="navigate"){
    e.respondWith(fetch(r).then(function(res){return put(r,res)}).catch(function(){return caches.match(r,{ignoreSearch:true}).then(function(hit){return hit||caches.match("index.html")})}));return}
  e.respondWith(caches.match(r).then(function(hit){
    var net=fetch(r).then(function(res){return put(r,res)}).catch(function(){return hit});
    return hit||net}))});
