import {test} from 'node:test';
import assert from 'node:assert/strict';
import {fronts} from '../fronts.mjs';

const empty = () => ({width:16, height:16, data:Buffer.alloc(16*16*4)});
const at = (x,y) => 4*(y*16+x);
const key = {rects:[[4,4,12,12]], opening:{endY:8, channel:0, relativeTo:1, threshold:[0,10]}};

test('open front preserves coordinates, original pixels and the opaque hem', () => {
  const page = empty(), src = empty();
  src.data.set([225,180,172,255], at(5,5));
  src.data.set([50,125,24,128], at(6,5));
  src.data.set([165,160,91,200], at(7,6));
  src.data.set([225,180,172,255], at(5,9));
  const result = fronts(src, page, key);
  assert.equal(result.data[at(5,5)+3], 0);
  assert.equal(result.data[at(6,5)+3], 128);
  assert.equal(result.data[at(7,6)+3], 100);
  assert.equal(result.data[at(5,9)+3], 255);
  assert.equal(src.data[at(5,5)+3], 255);
  assert.deepEqual(page, empty());
});

test('refuse missing openings, a covered margin and an out-of-page front', () => {
  const page = empty();
  assert.throws(() => fronts(empty(),page,key), /missing opening/);
  page.data[at(3,3)+3] = 1;
  assert.throws(() => fronts(empty(),page,key), /margin/);
  assert.throws(() => fronts(empty(),page,{...key,rects:[[4,4,16,12]]}), /Invalid UV/);
});
