import assert from 'node:assert/strict';
import test from 'node:test';
import {retouch} from '../retouch.mjs';
import {tonePanel,toneTransform} from '../tone.mjs';
import {register} from '../material.mjs';

const straight=[[0,0],[255,255]];
const grade={key:[1,-2,1,5,16],red:straight,green:[[0,0],[150,180],[255,255]],blue:straight};

function fixture() {
  const size=12, offset=4*(size*5+4);
  const old=Buffer.alloc(size*size*4,255);
  const page={width:size,height:size,data:Buffer.from(old)};
  page.data[0]=23; // The SDK export can have different RGB padding.
  const layout=sha256=>({version:1,rig:{canvas:[80,100]},atlas:{size},layers:[
    {id:'front',rect:[5,5,7,9],atlas:[1,1],sha256},
    {id:'bow',rect:[1,2,2,2],atlas:[9,9],sha256:'same'}
  ]});
  const before={image:{...page,data:old},layout:layout('old')};
  const after={image:{...page,data:Buffer.from(old)},layout:layout('new')};
  after.image.data[offset]=37;
  return {page,before,after,offset};
}

test('retouch changes only the intended colour and keeps export padding',()=>{
  const {page,before,after,offset}=fixture();
  const result=retouch(page,before,after,['front']);
  const expected=Buffer.from(page.data);
  expected[offset]=37;
  assert.deepEqual(result.image.data,expected);
  assert.deepEqual(result.panels,{front:1});
  assert.equal(page.data[offset],255);
  assert.equal(before.image.data[offset],255);
});

test('rejects new geometry, moved panels, hidden changes and wrong selection',()=>{
  const {page,before,after}=fixture();
  const check=ids=>()=>retouch(page,before,after,ids);
  for(const ids of [[],['bow'],['front','bow'],['front','front']]) assert.throws(check(ids),/panels/);
  after.layout.rig.canvas[0]++;
  assert.throws(check(['front']),/Rig/);
  after.layout.rig.canvas[0]--;
  after.layout.layers[1].atlas[0]--;
  assert.throws(check(['front']),/layout/);
  after.layout.layers[1].atlas[0]++;
  after.image.data[0]=20;
  assert.throws(check(['front']),/outside/);
});

test('rejects colour mismatch on the export and changes in opacity',()=>{
  const {page,before,after,offset}=fixture();
  const apply=()=>retouch(page,before,after,['front']);
  page.data[offset]--;
  assert.throws(apply,/colour/);
  page.data[offset]++;
  after.image.data[offset+3]--;
  assert.throws(apply,/Opacity/);
  before.image.data[offset+3]--;
  assert.throws(apply,/Opacity/);
});

test('colour key preserves neutral textiles, highlights, alpha and the top of a panel',()=>{
  const row=[221,150,129,150, 200,201,183,255, 242,223,203,255, 253,250,247,255];
  const image={width:4,height:2,data:Buffer.from([...row,...row])};
  tonePanel(image,10,toneTransform({...grade,strength:[[10,0],[11,1]]}));
  assert.deepEqual([...image.data],[...row,221,180,129,150,...row.slice(4)]);
  assert.throws(()=>toneTransform({...grade,blue:[[0,1],[0,2]]}),/curve/);
  assert.throws(()=>toneTransform({...grade,red:[[0,90],[255,19]]}),/curve/);
  assert.throws(()=>toneTransform({...grade,key:[1,0,0,5,5]}),/key/);
});

test('only an exact declared grade may reach antialiased colours, preserving SDK opacity',()=>{
  const {page,before,after,offset}=fixture();
  before.layout.layers[0].sheet=after.layout.layers[0].sheet='shared';
  after.layout.documents=[{id:'shared',tone:grade}];
  before.image.data.set([221,150,129,172],offset);
  after.image.data.set([221,180,129,172],offset);
  page.data.set([221,149,129,171],offset);
  const apply=()=>retouch(page,before,after,['front']);
  assert.deepEqual([...apply().image.data.subarray(offset,offset+4)],[221,180,129,171]);
  after.image.data[offset+1]--;
  assert.throws(apply,/Unregistered/);
  after.image.data[offset+1]++;
  page.data[offset+1]=20;
  assert.throws(apply,/edge/);
});

test('replacement uses the same curves once before blending with the already corrected base',()=>{
  const {page,after}=fixture();
  const source={...page,data:Buffer.from(page.data)};
  for(let i=0;i<page.data.length;i+=4) {
    page.data.set([221,180,129,255],i);
    source.data.set([221,150,129,255],i);
  }
  after.layout.layers[0].sheet='panel';
  after.layout.documents=[{id:'panel',tone:grade}];
  const spec={version:1,maps:[{pieces:['front'],rows:[[2,1,5,1,11,8],[14,9,5,1,11,8]],fade:[2,8,11,14]}]};
  assert.deepEqual(register(page,source,after.layout,spec).image.data,page.data);
});
