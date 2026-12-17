  /* ---- Canlı turnuva linki (#l=KİMLİK, yönetici: &k=ANAHTAR). Veri: Supabase `turnuvolt` projesi, yalnız tv_* işlevleri; tablo ve testler TurnuVolt_Local/canli ---- */
  (function(){
    var L=F.live; if(!L) return;
    var API='https://upsbsdsknozhymxmlyyd.supabase.co/rest/v1/rpc/', PK='sb_publishable_2RWs-NluC9QK-yiD6tAOpg_bQCtaXqN';   /* PK herkese açık anahtar; tabloya erişim vermez */
    function $(i){ return D.getElementById('lv-'+i); }
    function rnd(n){ var A='abcdefghjkmnpqrstuvwxyz23456789',s='',b=new Uint8Array(1); while(s.length<n){ crypto.getRandomValues(b); if(b[0]<248) s+=A[b[0]%31]; } return s; }
    function store(v){ try{ if(v===undefined) return JSON.parse(localStorage.getItem('tv_live')||'{}')||{}; localStorage.setItem('tv_live',JSON.stringify(v)); }catch(_){ return {}; } }
    function remember(id,n,k){ var s=store(); s[id]={n:n,k:k}; store(s); }
    function ev(n){ try{ W.goatcounter.count({path:'tv/'+String(F.lang).toLowerCase()+'/'+n,title:'Canlı turnuva',event:true}); }catch(_){} }
    function rpc(f,b){ return fetch(API+f,{method:'POST',cache:'no-store',headers:{apikey:PK,'Content-Type':'application/json'},body:JSON.stringify(b)}).then(function(r){ if(!r.ok) throw new Error(r.status); return r.json(); }); }
    function load(id,v){ return rpc('tv_oku',{p_id:id,p_v:v||0}); }

    /* kurma kartı */
    W.lvOffer=function(res){ $('new').hidden=false; $('win-w').hidden=res.format!=='league'; $('err').textContent=''; };
    $('form').addEventListener('submit',function(e){
      e.preventDefault(); if(!last) return;
      var n=$('name').value.replace(/\s+/g,' ').trim(), go=$('go'), id=rnd(10), key=rnd(20), t=last.teams.join('\n');
      if(!n){ $('err').textContent=L.err_name; $('name').focus(); return; }
      if(t.length>4000){ $('err').textContent=L.err_long; return; }
      go.disabled=true; go.textContent=L.creating; $('err').textContent='';
      rpc('tv_kur',{p_id:id,p_key:key,p_n:n,p_f:last.format,p_d:!!(last.format==='league'&&last.double),p_w:+$('win').value,p_t:t,p_g:F.lang}).then(function(){
        remember(id,n,key); ev('canli-kur');
        history.pushState(null,'',location.pathname+'#l='+id); open(id,key); W.scrollTo(0,0);
      },function(){ $('err').textContent=L.err_net; }).then(function(){ go.disabled=false; go.textContent=L.create; });
    });
    var mine=store(), ids=Object.keys(mine).slice(-8).reverse();
    if(ids.length){ ids.forEach(function(i){ var a=D.createElement('a'); a.href='#l='+i; a.textContent=mine[i].n; $('mine').appendChild(a); }); $('mine').hidden=false; }

    /* turnuva ekranı */
    var id, key, P, S, rounds, poll, half={}, shown={}, dirty={}, timer, busy=false, again=false;
    function parse(s){ var o={}; s.split(';').forEach(function(x){ var m=/^(\d+):(\d{1,3})-(\d{1,3})([ha]?)$/.exec(x); if(m) o[m[1]]=[+m[2],+m[3],m[4]]; }); return o; }
    function pack(o){ return Object.keys(o).map(function(k){ return k+':'+o[k][0]+'-'+o[k][1]+(o[k][2]||''); }).join(';'); }
    function take(pub){
      P=pub; S=parse(P.s); for(var k in dirty){ if(dirty[k]) S[k]=dirty[k]; else delete S[k]; }
      var t=P.t.split('\n'); rounds=P.f==='league'?league(t,P.d):knockout(t);
    }
    function winner(no){ var r=S[no]; return r?(r[0]>r[1]?'h':r[1]>r[0]?'a':r[2]||null):null; }
    /* eleme: {t:ad} ya da {w:maç no} → takım adı */
    var byNo={};
    function team(s){ if(s.t!=null) return s.t; var m=byNo[s.w], w=winner(s.w); return m&&w?team(m[w]):null; }
    function table(){
      var T0={}, names=P.t.split('\n'); names.forEach(function(n){ T0[n]={n:n,p:0,w:0,d:0,l:0,f:0,a:0,pt:0}; });
      var k=0; rounds.forEach(function(rd){ rd.m.forEach(function(p){ var r=S[k++]; if(!r) return; var h=T0[p[0]],a=T0[p[1]];
        h.p++;a.p++;h.f+=r[0];h.a+=r[1];a.f+=r[1];a.a+=r[0];
        if(r[0]===r[1]){h.d++;a.d++;h.pt++;a.pt++;}else{ var x=r[0]>r[1]?h:a,y=x===h?a:h; x.w++;y.l++;x.pt+=P.w; } }); });
      var rows=names.map(function(n){return T0[n]}).sort(function(x,y){ return y.pt-x.pt||(y.f-y.a)-(x.f-x.a)||y.f-x.f||x.n.localeCompare(y.n,F.locale); });
      $('tb').innerHTML=rows.map(function(r,i){ return '<tr><td>'+[i+1,'<bdi>'+esc(r.n)+'</bdi>',r.p,r.w,r.d,r.l,'<bdi dir="ltr">'+(r.f-r.a>0?'+':'')+(r.f-r.a)+'</bdi>','<b>'+r.pt+'</b>'].join('</td><td>')+'</td></tr>'; }).join('');
      $('tbl').hidden=false;
    }
    function row(k,h,a,ph,pa,ko,no){
      var r=S[k], q=r||half[k]||['',''], w=ko?winner(k):(r&&r[0]!==r[1]?(r[0]>r[1]?'h':'a'):''), tie=ko&&r&&r[0]===r[1], mid;
      function nm(t,p,s){ if(t==null) return '<span class="ph">'+esc(p)+'</span>'; return key&&tie?'<button type="button" class="tm" data-k="'+k+'" data-s="'+s+'">'+esc(t)+'</button>':esc(t); }
      if(key&&h!=null&&a!=null) mid=[0,1].map(function(i){ return '<input type="number" inputmode="numeric" min="0" max="999" data-k="'+k+'" data-i="'+i+'" aria-label="'+esc(i?a:h)+'" value="'+q[i]+'">'; }).join('–');
      else mid=r?'<span class="sc">'+r[0]+' – '+r[1]+'</span>':'VS';
      return '<li data-row="'+k+'" class="'+(w?'won-'+w:'')+'">'+(no?'<span class="no">#'+no+'</span>':'')+'<span class="h">'+nm(h,ph,'h')+'</span><span class="v" dir="ltr">'+mid+'</span><span class="a">'+nm(a,pa,'a')+'</span>'+
        (tie&&w?'<span class="thr">'+esc(fmt(L.through,w==='h'?h:a))+'</span>':'')+'</li>';
    }
    function champ(){ var f=rounds[rounds.length-1].m[0], ch=winner(f.no)&&team({w:f.no}); $('champ').hidden=!ch; $('champ').textContent=ch?'🏆 '+F.champ+': '+ch:''; }
    function draw(full){
      var html='', k=0, act=D.activeElement, foc=act&&act.dataset&&act.dataset.k!=null&&act.dataset.i!=null?[act.dataset.k,act.dataset.i]:null;
      if(P.f==='league') rounds.forEach(function(rd,i){
        html+='<div class="rc"><h3>'+esc(fmt(T.week,i+1))+'</h3><ol>'+rd.m.map(function(p){ return row(k++,p[0],p[1]); }).join('')+(rd.bye!=null?'<li class="bye">'+esc(fmt(T.byeRow,rd.bye))+'</li>':'')+'</ol></div>'; });
      else {
        byNo={}; rounds.forEach(function(rd){ rd.m.forEach(function(m){ byNo[m.no]=m; }); });
        rounds.forEach(function(rd){ html+='<div class="rc ko"><h3>'+esc(rd.name)+'</h3><ol>'+rd.m.map(function(m){ return row(m.no,team(m.h),team(m.a),sideText(m.h),sideText(m.a),true,m.no); }).join('')+
          rd.byes.map(function(t){ return '<li class="bye">'+esc(fmt(T.koBye,t))+'</li>'; }).join('')+'</ol></div>'; });
champ();
      }
      /* Yalnız değişen satır yenilenir: yazılmakta olan skor ve telefon klavyesi kaybolmasın */
      var box=$('rounds'), tmp=D.createElement('div'), next={}; tmp.innerHTML=html;
      [].forEach.call(tmp.querySelectorAll('[data-row]'),function(li){ next[li.dataset.row]=li.outerHTML.replace(/ value="\d*"/g,''); });
      if(full||!box.firstChild) box.innerHTML=html;
      else [].forEach.call(tmp.querySelectorAll('[data-row]'),function(li){ var k=li.dataset.row; if(next[k]!==shown[k]) box.querySelector('[data-row="'+k+'"]').replaceWith(li); });
      shown=next;
      if(foc){ var el=box.querySelector('input[data-k="'+foc[0]+'"][data-i="'+foc[1]+'"]'); if(el&&el!==D.activeElement) el.focus(); }
      if(P.f==='league') table();
    }
    /* elemede bir maçın sonucu değişirse ondan beslenen sonraki turların skoru geçersizleşir */
    function clearNext(no){ rounds.forEach(function(rd){ rd.m.forEach(function(m){ if(m.h.w===no||m.a.w===no){ delete half[m.no]; if(S[m.no]){ delete S[m.no]; dirty[m.no]=null; } clearNext(m.no); } }); }); }
    function change(k,v){
      var old=P.f==='knockout'?winner(k):null;
      if(v) S[k]=v; else delete S[k]; dirty[k]=v||null;
      if(P.f==='knockout'&&winner(k)!==old) clearNext(+k);
      $('state').textContent=L.saving; clearTimeout(timer); timer=setTimeout(save,700);
    }
    function save(tries){
      if(busy){ again=true; return; } busy=true; tries=typeof tries==='number'?tries:0;
      var sent=dirty, v=P.v, body=pack(S); dirty={};
      function back(){ for(var k in sent) if(!(k in dirty)) dirty[k]=sent[k]; }
      rpc('tv_yaz',{p_id:id,p_key:key,p_v:v,p_s:body}).then(function(nv){
        if(nv===null){ busy=false; return gone(); }
        if(nv===0){ back(); if(tries>=3) return fail();   /* başka cihaz önce yazmış: son hali al, üstüne bizimkini ekle */
          return load(id).then(function(p){ busy=false; if(!p) return gone(); take(p); draw(true); save(tries+1); }); }
        P.v=nv; P.s=body; busy=false; if(again||Object.keys(dirty).length){ again=false; save(); } else $('state').textContent=L.saved;
      }).catch(function(){ back(); fail(); });
      function fail(){ busy=false; $('state').textContent=L.err_net; clearTimeout(timer); timer=setTimeout(save,5000); }
    }
    $('rounds').addEventListener('input',function(e){
      var k=e.target.dataset.k; if(k==null) return;
      var v=[].map.call($('rounds').querySelectorAll('input[data-k="'+k+'"]'),function(i){ return i.value.trim(); });
      if(v[0]===''||v[1]===''){ half[k]=v; if(S[k]) change(k,null); }
      else { delete half[k]; v=v.map(function(x){ return Math.max(0,Math.min(999,parseInt(x,10)||0)); }); change(k,[v[0],v[1],'']); }
      if(P.f==='league') table(); else champ();
    });
    $('rounds').addEventListener('change',function(){ setTimeout(function(){ draw(); },0); });
    $('rounds').addEventListener('click',function(e){ var b=e.target.closest('button.tm'); if(!b) return; var r=S[b.dataset.k]; if(r){ change(b.dataset.k,[r[0],r[1],b.dataset.s]); draw(); } });

    function gone(){ clearInterval(poll); clearTimeout(timer); $('owner').hidden=$('tbl').hidden=$('mh').hidden=$('champ').hidden=true; $('rounds').innerHTML=''; $('guest').hidden=false;
      [].forEach.call(D.querySelectorAll('#lv-guest .lv-wa,#lv-guest .lv-copy'),function(x){ x.hidden=true; }); D.querySelector('.dtitle').textContent=L.missing; $('msg').textContent=L.missing_p; }
    function link(){ return location.origin+location.pathname+'#l='+id; }
    function show(){
      D.querySelector('.dtitle').textContent=P.n; D.title=P.n+' | TurnuVolt';
      $('msg').innerHTML=key?'':'<span class="lv-live">● '+esc(L.live)+'</span>'; $('owner').hidden=!key; $('guest').hidden=!!key; $('mh').hidden=false; $('ko-hint').hidden=P.f==='league';
      [].forEach.call(D.querySelectorAll('.lv-wa'),function(a){ a.href='https://wa.me/?text='+encodeURIComponent(fmt(L.wa_text,P.n)+'\n'+link()); });
      draw(true);
    }
    function check(){ if(D.hidden||busy||Object.keys(dirty).length) return; load(id,P.v).then(function(p){ if(!p) return gone(); if(p.v>P.v&&p.n&&!busy&&!Object.keys(dirty).length){ take(p); show(); } },function(){}); }
    function open(i,k){
      id=i; key=k||null; D.documentElement.classList.add('is-live'); D.getElementById('lv').hidden=false; $('msg').textContent=L.loading;
      $('th').innerHTML=['#'].concat(F.cols).map(function(c){ return '<th>'+esc(c)+'</th>'; }).join('');
      $('own').href=location.pathname;
      load(id).then(function(p){
        if(!p) return gone();
        take(p); if(key) remember(id,P.n,key); else ev('canli-izle'); show();
        /* sayfa açıkken 10 saniyede bir yeni skor var mı diye bakar */
        poll=setInterval(check,10000); D.addEventListener('visibilitychange',check);
      },function(){ $('msg').textContent=L.err_net; setTimeout(function(){ open(i,k); },4000); });
    }
    [].forEach.call(D.querySelectorAll('.lv-copy'),function(b){ b.addEventListener('click',function(){ copy(link(),this,T.linkCopied); ev('canli-paylas'); }); });
    [].forEach.call(D.querySelectorAll('.lv-wa'),function(b){ b.addEventListener('click',function(){ ev('canli-paylas'); }); });
    $('admin').addEventListener('click',function(){ copy(link()+'&k='+key,this,T.linkCopied); });
    $('del').addEventListener('click',function(){ var b=this;
      if(!b.dataset.sure){ b.dataset.sure=1; b.textContent=L.del2; setTimeout(function(){ delete b.dataset.sure; b.textContent=L.del; },5000); return; }
      clearTimeout(timer); rpc('tv_sil',{p_id:id,p_key:key}).then(function(){ var s=store(); delete s[id]; store(s); gone(); D.querySelector('.dtitle').textContent=L.deleted; $('msg').textContent=''; },function(){ $('state').textContent=L.err_net; });
    });
    var h=new URLSearchParams(location.hash.slice(1)), hid=h.get('l');
    W.addEventListener('hashchange',function(){ if(/[#&]l=/.test(location.hash)) location.reload(); });
    W.addEventListener('popstate',function(){ if(id&&!/[#&]l=/.test(location.hash)) location.reload(); });
    if(hid&&/^[a-z2-9]{10}$/.test(hid)){
      var hk=h.get('k'); if(hk&&/^[a-z2-9]{20}$/.test(hk)) history.replaceState(null,'',location.pathname+location.search+'#l='+hid); else hk=(store()[hid]||{}).k;
      open(hid,hk);
    } else if(hid){ D.documentElement.classList.add('is-live'); D.getElementById('lv').hidden=false; gone(); }
  })();
