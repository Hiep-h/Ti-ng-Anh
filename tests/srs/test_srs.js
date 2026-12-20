// Kiểm thử bản JS của lịch ôn SRS (index.html) theo fixture tools/test_vstep_srs.py (Đốm, lô 23).
// Chạy: node tests/srs/test_srs.js
const fs=require('fs'),path=require('path'),assert=require('assert');
const html=fs.readFileSync(path.join(__dirname,'../../index.html'),'utf8');
const a=html.indexOf('const SRS={'),b=html.indexOf('\n};\n',a);
const SRS=new Function(html.slice(a,b+3)+';return SRS;')();
const D='2026-12-20',day=n=>SRS.add(D,n);
const src={vocab:'vocab_recall',grammar:'grammar_scored',error:'error_scored'};
const ev=(n,d=0,rating='good',kind='vocab',kw={})=>Object.assign({kind,id:'word',version:1,event_id:String(n),local_date:day(d),source:src[kind],rating,independent:true},kw);
const cand=(id,kind='vocab',kw={})=>Object.assign({kind,id,version:1,minutes:1,approved:true,authorized:true,exact_version:true},kw);
const T=(s,e,seen)=>SRS.transition(s,e,seen||new Set());
const throws=f=>assert.throws(f,e=>e.srs===true);
const tests={
  timezone(){assert.equal(SRS.day(Date.UTC(2026,11,19,17)),D);assert.equal(SRS.day(Date.UTC(2026,11,19,16,59)),'2026-12-19');assert.equal(SRS.ms(D),Date.UTC(2026,11,19,17));},
  first_good(){const [s,ok]=T(null,ev(1));assert(ok);assert.deepEqual([s.step,s.due_date],[0,'2026-12-21']);},
  spacing(){let s=null;[0,1,4,11,25,55].forEach((d,i)=>{[s]=T(s,ev(i,d));assert.equal(s.step,Math.min(i,4));});assert.equal(s.due_date,day(85));},
  hard_easy(){let [s]=T(null,ev(1));[s]=T(s,ev(2,1,'easy'));assert.equal(s.step,1);[s]=T(s,ev(3,4,'easy'));assert.equal(s.step,3);[s]=T(s,ev(4,18,'hard'));assert.equal(s.step,2);},
  early_and_same_day(){const [s]=T(null,ev(1)),[a]=T(s,ev(2,0,'easy'));assert.equal(a.due_date,s.due_date);assert.equal(a.successes,1);},
  guided(){assert.equal(T(null,ev(1,0,'good','vocab',{independent:false}))[0],null);const [s]=T(null,ev(2)),[a]=T(s,ev(3,1,'good','vocab',{independent:false}));assert.equal(a.step,s.step);},
  lapse_duplicate(){const [s]=T(null,ev(1,0,'again')),[a]=T(s,ev(2,0,'again'),new Set(['1']));assert.equal(a.lapses,1);
    assert.deepEqual(T(a,ev(2,0,'again'),new Set(['1','2'])),[a,false]);const [t]=T(a,ev(3,1,'again'));assert.equal(t.lapses,2);},
  overdue_no_penalty(){const [s]=T(null,ev(1)),[t]=T(s,ev(2,20));assert.equal(t.due_date,day(23));},
  error_resolve_reopen(){assert.equal(T(null,ev(1,0,'good','error'))[0],null);let [s]=T(null,ev(2,0,'again','error'));[s]=T(s,ev(3,1,'good','error'));assert(!s.resolved);
    [s]=T(s,ev(4,4,'good','error'));assert(s.resolved);[s]=T(s,ev(5,5,'again','error'));assert(!s.resolved);},
  invalid(){const [s]=T(null,ev(1));for(const bad of [ev(2,-1),ev(2,0,'good','vocab',{version:2}),ev(2,0,'good','vocab',{source:'client'}),ev(2,0,'bogus')])throws(()=>T(s,bad));
    throws(()=>T(null,ev(2,0,'easy','grammar')));},
  queue_oldest_caps(){const cs=[cand('new'),cand('word'),cand('err','error'),cand('bad','vocab',{approved:false})];
    const [a]=T(null,ev(1,-4)),[b]=T(null,ev(2,-4,'again','error',{id:'err'}));const st={'vocab|word|1':a,'error|err|1':b};
    const out=SRS.queue(D,15,cs,st);assert.deepEqual(out.items.map(x=>x.id),['err','word','new']);assert.deepEqual(out,SRS.queue(D,15,cs.slice().reverse(),st));},
  backlog_blocks_new(){const [a]=T(null,ev(1,-4)),q=SRS.queue(D,15,[cand('new'),cand('word','vocab',{minutes:8})],{'vocab|word|1':a});assert.deepEqual(q.items,[]);assert.equal(q.unserved_due,1);},
  retry(){assert(!SRS.retryAllowed(1,0));assert(SRS.retryAllowed(2,0));assert(!SRS.retryAllowed(3,1));},
  policy(){const p=JSON.parse(fs.readFileSync(path.join(__dirname,'policy.json'),'utf8'));assert.deepEqual(p.interval_days,SRS.IV);
    assert.deepEqual(Object.fromEntries(Object.entries(p.review_caps).map(([k,v])=>[+k,v])),SRS.CAP);}
};
let fail=0;for(const [n,f] of Object.entries(tests)){try{f();console.log('PASS',n);}catch(e){fail++;console.log('FAIL',n,e.message);}}
console.log(`${Object.keys(tests).length-fail}/${Object.keys(tests).length} PASS`);process.exit(fail?1:0);
