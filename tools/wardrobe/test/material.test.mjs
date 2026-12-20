import test from 'node:test';
import assert from 'node:assert/strict';
import {register} from '../material.mjs';

const rgba=(x,y)=>[16*x,16*y,33,255];
const image=(w,h)=>({width:w,height:h,data:Buffer.from(Array.from({length:w*h},(_,i)=>
  rgba(i%w,Math.floor(i/w))).flat())});
const pixel=(im,x,y)=>Array.from(im.data.subarray(4*(y*im.width+x),4*(y*im.width+x+1)));
const layout={atlas:{size:8},layers:[
  {id:'coat',rect:[2,2,4,4],atlas:[1,1]},
  {id:'pin',rect:[3,3,1,1],atlas:[6,6]},
  {id:'sleeve',rect:[1,1,1,1],atlas:[6,1]}
]};
const map={pieces:['coat'],rows:[[2,1,2,0,4,3,5,4],[5,4,2,0,4,3,5,4]],bias:[1,-1,0]};
const spec={version:1,maps:[map],clear:['pin']};

test('alternate material reuses fixed UVs, respects alpha, accessory removal and other panels',()=>{
  const base=image(8,8), art=image(6,6);
  base.data[4*(2*8+2)+3]=106;
  const before=Buffer.from(base.data);
  const a=register(base,art,layout,spec);
  assert.deepEqual(a.touched,['coat','pin']);
  assert.deepEqual(pixel(a.image,1,1),[1,15,33,255]);
  assert.deepEqual(pixel(a.image,2,2),[25,31,33,106]);
  assert.deepEqual(pixel(a.image,4,4),[65,63,33,255]);
  assert.deepEqual(pixel(a.image,6,6),[0,0,0,0]);
  assert.deepEqual(pixel(a.image,6,1),rgba(6,1));
  assert.deepEqual(base.data,before);
  assert.deepEqual(register(base,art,layout,spec).image.data,a.image.data);
});
test('colour fade and coverage fade have separate effects',()=>{
  const base=image(8,8), art=image(6,6);
  function paint(config) {return register(base,art,layout,{...spec,maps:[{...map,...config}]}).image;}
  const faded=paint({fade:[2,4,6,7]});
  assert.deepEqual(pixel(faded,1,1),rgba(1,1));
  assert.deepEqual(pixel(faded,2,2),[29,32,33,255]);
  const masked=paint({opacity:[2,4,6,7]});
  assert.equal(pixel(masked,1,1)[3],0);
  assert.equal(pixel(masked,2,2)[3],128);
  assert.equal(pixel(masked,3,3)[3],255);
});
test('rejects unknown, duplicated, transparent, out-of-bounds and folded input',()=>{
  const base=image(8,8), art=image(6,6);
  for(const [patch,re] of [
    [{clear:['none']},/Missing panel/],
    [{clear:['coat']},/Duplicate/],
    [{maps:[{...map,rows:[[1,1,1,1,3,4],[2,2,3,1,2,3]]}]},/Folded/],
    [{maps:[{...map,rows:[[1,1,1,0,3,4],[2,7,1,0,3,4]]}]},/Outside/],
    [{maps:[{...map,opacity:[1,1,2,3]}]},/Invalid fade/],
  ]) assert.throws(()=>register(base,art,layout,{...spec,...patch}),re);
  art.data.fill(0);
  assert.throws(()=>register(base,art,layout,spec),/Transparent/);
});
