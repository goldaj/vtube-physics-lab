/** Reserve open fronts at the original UVs on an added mobile page.
 * A renderer can then use the real garment underneath, with no second mesh. */
import fs from 'node:fs';
import {pathToFileURL} from 'node:url';
import {PNG} from 'pngjs';
import {hash} from './layers.mjs';

export function fronts(source, page, {rects, opening}) {
  const {width:w, height:h} = page;
  if (source.width !== w || source.height !== h || !Array.isArray(rects) || !rects.length)
    throw Error('Expected two matching pages and at least one UV region');
  const {endY,channel,relativeTo,threshold:[lo,hi]} = opening;
  if (![channel, relativeTo].every(i => Number.isInteger(i) && i>=0 && i<3)
      || channel===relativeTo || !Number.isInteger(endY) || !(lo<hi && lo>=-255 && hi<=255))
    throw Error('Invalid opening key');
  const out = {...page, data:Buffer.from(page.data)};
  for (const [left,top,right,bottom] of rects) {
    if (![left,top,right,bottom].every(Number.isInteger) || left<4 || left>=right || right>w-4
        || top<4 || top>=endY || endY>bottom || bottom>h-4)
      throw Error('Invalid UV region');
    let removed = 0, kept = 0;
    for (let y=top-4; y<bottom+4; y++) for (let x=left-4; x<right+4; x++) {
      const i = 4*(y*w+x);
      if (out.data[i+3]) throw Error('UV region or its margin already occupied');
      if (x<left || x>=right || y<top || y>=bottom || !source.data[i+3]) continue;
      const d = source.data[i+channel] - source.data[i+relativeTo];
      const key = y<endY ? Math.min(1,Math.max(0,(d-lo)/(hi-lo))) : 0;
      out.data.set(source.data.subarray(i,i+3), i);
      out.data[i+3] = Math.round(source.data[i+3]*(1-key));
      if (source.data[i+3]>127 && key===1) removed++;
      if (out.data[i+3]>127) kept++;
    }
    if (!removed || !kept) throw Error('Empty front or missing opening');
  }
  return out;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const [config,from,base,dest] = process.argv.slice(2);
  const recipe = JSON.parse(config), data = fs.readFileSync(from);
  if (hash(data)!==recipe.sha256) throw Error('UV source changed');
  const output = fronts(PNG.sync.read(data),PNG.sync.read(fs.readFileSync(base)),recipe);
  fs.writeFileSync(dest,PNG.sync.write(output),{flag:'wx'});
}
