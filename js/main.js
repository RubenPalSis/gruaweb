// Mensaje de WhatsApp con contexto de la página y medición de clics y conversiones (si hay gtag)
document.querySelectorAll('a[data-track]').forEach(function(a){
  var originalLink=a.href;
  a.addEventListener('click',function(){
    if(typeof gtag==='function'){
      gtag('event',a.dataset.track,{link_url:originalLink,page_location:location.href});
      // Conversión "Contacto" de Google Ads (llamada o WhatsApp); beacon para que llegue aunque se salga de la página
      if(window.ADS_CONVERSION)gtag('event','conversion',{send_to:window.ADS_CONVERSION,transport_type:'beacon'});
    }
  });
});
var y=document.getElementById('year');if(y)y.textContent=new Date().getFullYear();
// Selector de idioma: se cierra al pulsar fuera o con Escape
var lang=document.querySelector('details.lang');
if(lang){
  document.addEventListener('click',function(e){if(lang.open&&!lang.contains(e.target))lang.open=false;});
  document.addEventListener('keydown',function(e){if(e.key==='Escape')lang.open=false;});
}
// Medir llamadas reales de Ads sin cambiar el contacto de WhatsApp ni el número
// normal: Google solo devuelve un desvío para visitas publicitarias elegibles.
var phoneLinks=Array.from(document.querySelectorAll('a[href="tel:+34671448639"]')).map(function(link){
  var walker=document.createTreeWalker(link,NodeFilter.SHOW_TEXT), node, labels=[];
  while((node=walker.nextNode())){
    if(/(?:\+34\s*)?671\s*44\s*86\s*39/.test(node.nodeValue)){
      labels.push({node:node,value:node.nodeValue});
    }
  }
  return {link:link,href:link.getAttribute('href'),labels:labels};
});
var phoneConsent=false, phoneRequest=0;
function resetPhoneLinks(){
  phoneLinks.forEach(function(entry){
    entry.link.setAttribute('href',entry.href);
    entry.labels.forEach(function(label){label.node.nodeValue=label.value;});
  });
}
function setPhoneTracking(allowed){
  if(phoneConsent===allowed)return;
  phoneConsent=allowed;
  var request=++phoneRequest;
  if(!allowed){resetPhoneLinks();return;}
  if(!phoneLinks.length||typeof gtag!=='function')return;
  gtag('config','AW-18499485989/ERpACJfitc4dEKWCn_VE',{
    phone_conversion_number:'671 44 86 39',
    phone_conversion_callback:function(formatted,mobile){
      if(!phoneConsent||request!==phoneRequest)return;
      if(typeof formatted!=='string'||typeof mobile!=='string')return;
      var dial=mobile.replace(/[\s()-]/g,'');
      if(!/^\+?[0-9]{9,15}$/.test(dial)||!/^\+?[0-9][0-9\s()-]{7,23}$/.test(formatted))return;
      if(dial==='671448639'||dial==='34671448639'||dial==='+34671448639'){
        resetPhoneLinks();return;
      }
      if(/^\d{9}$/.test(dial))dial='+34'+dial;
      else if(/^34\d{9}$/.test(dial))dial='+'+dial;
      phoneLinks.forEach(function(entry){
        entry.link.setAttribute('href','tel:'+dial);
        entry.labels.forEach(function(label){
          label.node.nodeValue=label.value.replace(/(?:\+34\s*)?671\s*44\s*86\s*39/,formatted);
        });
      });
    }
  });
}
// Aviso de cookies (Consent Mode de Google): se guarda la elección y se actualiza el consentimiento
var ck=document.getElementById('ck');
if(ck){
  var get=function(){try{return localStorage.getItem('ck')}catch(e){return null}};
  if(get()===null)ck.hidden=false;
  setPhoneTracking(get()==='1');
  ck.querySelectorAll('[data-ck]').forEach(function(b){
    b.addEventListener('click',function(){
      var ok=b.dataset.ck==='1',v=ok?'granted':'denied';
      try{localStorage.setItem('ck',b.dataset.ck)}catch(e){}
      if(typeof gtag==='function')gtag('consent','update',{ad_storage:v,ad_user_data:v,ad_personalization:v,analytics_storage:v});
      setPhoneTracking(ok);
      ck.hidden=true;
    });
  });
  document.querySelectorAll('.ck-open').forEach(function(b){b.addEventListener('click',function(){ck.hidden=false;});});
}
