import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {PNG} from 'pngjs';
import {readPsd} from 'ag-psd';
import {spanAt, cut, bleed, pack, traceHem, build, hash} from '../layers.mjs';

function swatch(w=20, h=20) {
  return {width:w, height:h, data:Buffer.from(Array.from({length:w*h},()=>[100,99,66,255]).flat())};
}
const panel = {id:'Panel',rows:[[2,1,18],[16,1,18]],holes:[[[6,7,10],[13,7,10]]]};
const pixel = (im,x,y,k=3) => im.data[(y*im.width+x)*4+k];

test('a scalloped upper edge reveals the limb only across the opening', () => {
  const source=swatch();
  const spec={...panel,holes:[],upperEdge:[[4,4],[8,8],[12,4],[16,8]]};
  const {im,x,y}=cut(source,spec);
  const alpha=(col,row)=>pixel(im,col-x,row-y);
  assert.equal(alpha(3,3),255);
  assert.equal(alpha(17,3),255);
  assert.deepEqual([4,8,12,16].map(col=>alpha(col,6)),[255,0,255,0]);
  assert.equal(alpha(6,6),128);
  assert.equal(alpha(6,8),255);
  assert.equal(pixel(source,8,6),255);
  for(const upperEdge of [[[4,4]], [[4,4],[4,5]], [[2,4],[20,5]], [[3,-1],[4,2]]])
    assert.throws(()=>cut(source,{...spec,upperEdge}),/upperEdge/);
});

test('cut honours both ends, holes, overlap fades and zero-alpha margins', () => {
  assert.deepEqual(spanAt([[0,2,4],[4,4,8]],2),[3,6]);
  assert.equal(spanAt(panel.rows,1),null);
  const {im,x,y} = cut(swatch(),{...panel,fade:[2,2]});
  assert.equal(pixel(im,3-x,2-y),0);
  assert.equal(pixel(im,3-x,3-y),128);
  assert.equal(pixel(im,3-x,6-y),255);
  assert.equal(pixel(im,8-x,8-y),0);
  assert.equal(pixel(im,7-x,8-y),128);
  assert.equal(pixel(im,0,9),0);
  assert.equal(pixel(im,im.width-1,9),0);
  assert.throws(()=>cut(swatch(),{rows:[[1,0,2],[1,1,2]]}),/increasing/);
  assert.throws(()=>cut(swatch(),{rows:[[21,0,2],[25,1,2]]}),/Invalid cut/);
});

test('trim follows the contrasting ribbon, rejects holes and suppresses one-pixel outliers', () => {
  const im=swatch(), option={box:[2,4,10,14],channel:0,relativeTo:1,limit:52,allowance:1};
  for(let x=2;x<=10;x++) im.data[4*(7*20+x)]=240;
  im.data[4*(11*20+7)]=250;
  assert.equal(traceHem(im,option).get(7),8);
  const layer=cut(im,{...panel,trim:option});
  assert.equal(pixel(layer.im,4-layer.x,9-layer.y),0);
  im.data[4*(7*20+4)]=100;
  assert.throws(()=>traceHem(im,option),/Missing contrasting trim/);
});

test('texture colour bleed cannot create opaque coverage', () => {
  const im=swatch(13,13);
  im.data.fill(0);
  im.data.set([139,21,56,255],4*(13*6+6));
  bleed(im,3);
  assert.equal(pixel(im,6,6),255);
  assert.equal(pixel(im,7,6),0);
  assert.equal(pixel(im,7,6,0),139);
  assert.equal(pixel(im,10,6,0),0);
});

test('packing preserves order, eight transparent pixels per side, no collisions, no overflow', () => {
  const items = [25,12,30,31,16,5,8].map((n,i)=>({im:{width:n,height:i+8}}));
  const xy=pack(items,128);
  assert.deepEqual(pack(items,128),xy);
  const seen=new Set();
  for(const [i,[x,y]] of xy.entries()) {
    const {width:w,height:h}=items[i].im;
    assert.ok(x>=8 && y>=8 && x+w<=120 && y+h<=120);
    for(let b=y-8;b<y+h+8;b++)for(let a=x-8;a<x+w+8;a++) {
      const k=b*128+a;
      assert.equal(seen.has(k),false);
      seen.add(k);
    }
  }
  assert.throws(()=>pack(items,32),/Atlas full/);
});

test('reconstruction excludes dark donors without replacing the shadow outside the mask', t => {
  const folder=fs.mkdtempSync(path.join(os.tmpdir(),'wardrobe-'));
  t.after(()=>fs.rmSync(folder,{recursive:true,force:true}));
  const art=swatch();
  for(let y=4;y<12;y++) art.data[4*(y*20+5)+1]=26;
  const image=PNG.sync.write(art);
  fs.writeFileSync(path.join(folder,'swatch.png'),image);
  const sheet={id:'Sheet',file:'swatch.png',sha256:hash(image),transform:[1,1,0,0],
    edge:{channel:0,relativeTo:1,limit:0,radius:0,minAnchor:90},
    underpaint:[[[4,6,9],[11,6,9]]],pieces:[{...panel,holes:[]}]};
  const dest=path.join(folder,'output');
  const result=build({version:1,rig:{selector:{id:'ParamLook'}},atlasSize:256,sheets:[sheet]},folder,dest);
  const [x,y]=result.layers[0].rect;
  const layer=PNG.sync.read(fs.readFileSync(path.join(dest,'Panel.png')));
  assert.equal(pixel(layer,6-x,7-y,1),99);
  assert.equal(pixel(layer,5-x,7-y,1),26);
});

test('deterministic PSD, declared layers and atlas from a synthetic swatch', t => {
  const folder=fs.mkdtempSync(path.join(os.tmpdir(),'wardrobe-'));
  t.after(()=>fs.rmSync(folder,{recursive:true,force:true}));
  const image=PNG.sync.write(swatch());
  fs.writeFileSync(path.join(folder,'swatch.png'),image);
  const sheet={id:'Sheet',file:'swatch.png',size:[20,20],sha256:hash(image),
    transform:[2,2,8,2],pieces:[panel,{id:'Pin',rows:[[6,7,10],[13,7,10]]}]};
  const recipe={version:1,rig:{selector:{id:'ParamLook'}},atlasSize:256,sheets:[sheet]};
  const a=path.join(folder,'a'), b=path.join(folder,'b');
  const base=build(recipe,folder,a);
  assert.deepEqual(base,build(recipe,folder,b));
  const psd=readPsd(fs.readFileSync(path.join(a,'Sheet.psd')),{skipLayerImageData:true,skipCompositeImageData:true});
  assert.deepEqual(psd.children.map(x=>x.name),['Panel','Pin']);
  const alt=swatch();
  for(let i=0;i<alt.data.length;i+=4) alt.data[i]=17;
  const variant=PNG.sync.write(alt);
  fs.writeFileSync(path.join(folder,'alternate.png'),variant);
  sheet.pieces[1].art={file:'alternate.png',sha256:hash(variant)};
  const c=build(recipe,folder,path.join(folder,'c'));
  assert.deepEqual(c.layers[0],base.layers[0]);
  assert.deepEqual(c.layers[1].atlas,base.layers[1].atlas);
  assert.notEqual(c.layers[1].sha256,base.layers[1].sha256);
  sheet.pieces[1].art.sha256=hash(image);
  assert.throws(()=>build(recipe,folder,path.join(folder,'d')),/changed/);
  const small=PNG.sync.write(swatch(19,20));
  fs.writeFileSync(path.join(folder,'alternate.png'),small);
  sheet.pieces[1].art.sha256=hash(small);
  assert.throws(()=>build(recipe,folder,path.join(folder,'e')),/Misaligned/);
  delete sheet.pieces[1].art;
  assert.throws(()=>build(recipe,folder,a),/EEXIST/);
  sheet.pieces.push(panel);
  assert.throws(()=>build(recipe,folder,b),/Duplicate/);
  sheet.sha256='bad';
  assert.throws(()=>build(recipe,folder,b),/changed/);
});
