/** Transfer colour corrections without changing alpha, UVs or the SDK export's padding. */
import fs from 'node:fs';
import path from 'node:path';
import {isDeepStrictEqual} from 'node:util';
import {pathToFileURL} from 'node:url';
import {PNG} from 'pngjs';
import {hash} from './layers.mjs';
import {toneTransform} from './tone.mjs';

function check(value, reason) {
  if (!value) throw new Error(reason);
}

export function retouch(page, before, after, ids) {
  const a=before.layout, b=after.layout;
  const size=a.atlas.size;
  check(a.version===1 && b.version===1 && isDeepStrictEqual(a.rig,b.rig),'Rig changed');
  check([page,before.image,after.image].every(im=>im.width===size && im.height===size)
    && size===b.atlas.size, 'Atlas size mismatch');
  const geometry=({sha256,...rest})=>rest;
  check(isDeepStrictEqual(a.layers.map(geometry),b.layers.map(geometry)), 'Panel layout changed');
  const changed=a.layers.filter((layer,i)=>layer.sha256!==b.layers[i].sha256);
  check(ids.length>0 && new Set(ids).size===ids.length &&
    isDeepStrictEqual(changed.map(l=>l.id).sort(),[...ids].sort()),'Unexpected changed panels');

  const pixels=Buffer.from(page.data), old=before.image.data, next=after.image.data;
  const tones=new Map((b.documents??[]).map(doc=>[doc.id,toneTransform(doc.tone)]));
  const panels=changed.map(({id,sheet,rect,atlas:[x,y]})=>({
    id,x,y,w:rect[2],h:rect[3],top:rect[1],adjust:tones.get(sheet),count:0
  }));
  const sample=new Uint8Array(3);
  let count=0;
  for(let p=0;p<pixels.length;p+=4) {
    if(old[p]===next[p] && old[p+1]===next[p+1] && old[p+2]===next[p+2] && old[p+3]===next[p+3]) continue;
    const x=(p/4)%size, y=Math.floor(p/4/size);
    check(old[p+3]===next[p+3], 'Opacity or edge changed');
    const alpha=old[p+3];
    if(!alpha && !pixels[p+3] && panels.some(box=>box.adjust && x>=box.x-4 && y>=box.y-4
      && x<box.x+box.w+4 && y<box.y+box.h+4)) continue; // Transparent bleed from the graded panel.
    const panel=panels.find(box=>x>box.x && x<box.x+box.w-1 && y>box.y && y<box.y+box.h-1);
    check(panel, 'Change outside the selected panel interiors');
    if(alpha!==255 || pixels[p+3]!==255) {
      // On an antialiased edge accept only a reproducible curve, never a freehand redraw.
      check(panel.adjust && alpha>0, 'Opacity or edge changed');
      sample.set(old.subarray(p,p+3));
      panel.adjust(sample,0,y-panel.y+panel.top);
      check(sample.every((c,i)=>c===next[p+i]),'Unregistered edge colour');
      // Cubism rounds premultiplied channels during export. Retain the exact SDK coverage.
      const coverage=pixels[p+3];
      check(Math.abs(coverage-alpha)<=3 && sample.every((_,i)=>
        Math.abs(old[p+i]*alpha-pixels[p+i]*coverage)<=5*255),'Different exported edge');
      if(!coverage) continue;
    } else {
      check(old[p]===pixels[p] && old[p+1]===pixels[p+1] && old[p+2]===pixels[p+2],
        'The exported colour does not match the previous artwork');
    }
    pixels.set(next.subarray(p,p+3),p);
    panel.count++;
    count++;
  }
  check(panels.every(p=>p.count>0),'Empty retouch');
  return {image:{data:pixels,width:size,height:size}, count,
    panels:Object.fromEntries(panels.map(p=>[p.id,p.count]))};
}

function load(folder) {
  const layout=JSON.parse(fs.readFileSync(path.join(folder,'layers.json'),'utf8'));
  check(layout.atlas.file==='atlas.png','Unknown atlas filename');
  const raw=fs.readFileSync(path.join(folder,'atlas.png'));
  check(hash(raw)===layout.atlas.sha256,'Atlas changed after assembly');
  return {layout,image:PNG.sync.read(raw)};
}

if(process.argv[1] && pathToFileURL(process.argv[1]).href===import.meta.url) {
  const [before,after,texture,ids,out]=process.argv.slice(2);
  const bytes=fs.readFileSync(texture);
  const {image,count,panels}=retouch(PNG.sync.read(bytes),load(before),load(after),JSON.parse(ids));
  const png=PNG.sync.write(image);
  fs.writeFileSync(out,png,{flag:'wx'});
  console.log(JSON.stringify({pixels:count,panels,previous:hash(bytes),sha256:hash(png),bytes:png.length}));
}
