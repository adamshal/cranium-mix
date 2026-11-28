#!/usr/bin/env node
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const messages=[];const c=vm.createContext({midi:{sendShortMsg:(...args)=>messages.push(args)}});
vm.runInContext(fs.readFileSync(path.join(__dirname,'../controllers/Pioneer_DDJ_FLX4_RX3/Pioneer-DDJ-FLX4-script.js'),'utf8'),c);
const update=c.PioneerDDJFLX4.peakMeterUpdate;
for(const [group,status] of [['[Channel1]',0xb0],['[Channel2]',0xb1]]){
 let previous=-1;
 for(const db of [-60,-48,-36,-24,-18,-12,-6,-3,-1,-.01,0,6]){
  update(10**(db/20),group);const [s,cc,level]=messages.at(-1);
  assert.equal(s,status);assert.equal(cc,2);assert(level>=previous);assert(Number.isInteger(level));
  if(db<0)assert(level<=100);else assert.equal(level,127);previous=level;
 }
 for(const peak of [0,-1,NaN,Infinity]){update(peak,group);assert.equal(messages.at(-1)[2],0);}
}
console.log('PASS: FLX4 peak-based dBFS metering, deck routing, real overload and invalid input');
