/** Deterministic pattern cuts, overlap allowances and atlas placement in source pixels. */
import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {pathToFileURL} from 'node:url';
import {PNG} from 'pngjs';
import {writePsdBuffer} from 'ag-psd';
import {tonePanel, toneTransform} from './tone.mjs';

export const hash = data => createHash('sha256').update(data).digest('hex');
const clamp = (v, min = 0, max = 1) => Math.min(max, Math.max(min, v));
const plainId = /^[a-zA-Z][a-zA-Z0-9_]{0,62}$/;
const check = (v, msg) => { if (!v) throw new Error(msg); };
const blank = (width, height) => ({width, height, data:new Uint8ClampedArray(width * height * 4)});
const png = im => PNG.sync.write({...im, data:Buffer.from(im.data.buffer, im.data.byteOffset, im.data.byteLength)});

export function spanAt(rows, y) {
  if (y < rows[0][0] || y > rows.at(-1)[0]) return null;
  let i = 1;
  while (rows[i][0] < y) i++;
  const [a, l, r] = rows[i-1], [b, u, v] = rows[i];
  const t = (y-a)/(b-a);
  return [l+(u-l)*t, r+(v-r)*t];
}

// Trace a contrasting ribbon across the area where a free hem crosses a leg.
// The outer lace stays on its own mesh including the turn allowance.
export function traceHem(im, config) {
  const {box:[x0,y0,x1,y1],channel,relativeTo,limit,allowance}=config;
  check([x0,y0,x1,y1,channel,relativeTo].every(Number.isInteger) && x0>=0 && y0>=0
    && x1>=x0 && x1<im.width && y1>=y0 && y1<im.height && Number.isFinite(allowance)
    && [channel,relativeTo].every(i=>i>=0 && i<3),'Invalid trim region');
  const bounds = new Map();
  for(let x=x0;x<=x1;x++) {
    for(let y=y1;y>=y0;y--) {
      const p=4*(y*im.width+x);
      if(im.data[p+3]>=128 && im.data[p+channel]-im.data[p+relativeTo]>=limit) {
        bounds.set(x,y+allowance);
        break;
      }
    }
    check(bounds.has(x),'Missing contrasting trim at x='+x);
  }
  // A three-sample median ignores isolated fully coloured embroidery pixels.
  return new Map([...bounds].map(([x,y])=>[x,[bounds.get(x-1)??y,y,bounds.get(x+1)??y].sort((a,b)=>a-b)[1]]));
}

function validateRows(rows) {
  check(rows.length >= 2 && rows.every((r,i) => r.length === 3 && r.every(Number.isFinite)
    && r[1] <= r[2] && (!i || rows[i-1][0] < r[0])),
    'Expected [y,left,right] rows in increasing y order');
}

// Extend *only* an explicitly masked, occluded seam, using the colours on its two sides.
// This avoids baking a removable accessory into the skin or gown below it.
function underpaint(im, regions, edge) {
  const {width:w, height:h, data} = im;
  for (const rows of regions) {
    validateRows(rows);
    const masked=[];
    for (let y=Math.max(0,Math.ceil(rows[0][0])); y<=Math.min(h-1,rows.at(-1)[0]); ++y) {
      const [left,right] = spanAt(rows, y);
      const a = clamp(Math.floor(left)-1,0,w-1), b = clamp(Math.ceil(right)+1,0,w-1);
      const start = (y*w+a)*4, end = (y*w+b)*4;
      for(let x=a+1;x<b;++x) {
        const t = (x-a)/(b-a);
        if(x>0 && x<w-1 && y>0 && y<h-1) masked.push((y*w+x)*4);
        for(let c=0;c<4;++c) data[(y*w+x)*4+c] = data[start+c]*(1-t)+data[end+c]*t;
      }
    }
    // Solve the discrete Laplace equation with fixed perimeter. A single
    // horizontal stretch would repeat stray edge pixels across the entire seam.
    const values=new Map(masked.map(i=>[i,[data[i],data[i+1],data[i+2],data[i+3]]]));
    if(edge) {
      // Extend the explicit perimeter by a few pixels for residual antialiasing.
      // Accept samples inside a caller-defined chroma range.
      const {channel,relativeTo,limit,radius,minAnchor=0}=edge;
      check(Number.isInteger(minAnchor) && minAnchor>=0 && minAnchor<=255,'Invalid anchor threshold');
      check([channel,relativeTo].every(c=>[0,1,2].includes(c)) &&
        Number.isInteger(radius) && radius>=0 && radius<=24,'Invalid edge tolerance');
      let front=masked.slice();
      for(let i=0;i<radius;i++){
        const next=[];
        for(const p of front) for(const q of [p-4,p+4,p-w*4,p+w*4]) {
          if(values.has(q)||q<w*4||q>=data.length-w*4||q%(w*4)===0||q%(w*4)===(w-1)*4) continue;
          if(data[q+3] && data[q+channel]-data[q+relativeTo]<limit) {
            values.set(q,[data[q],data[q+1],data[q+2],data[q+3]]);
            masked.push(q);
            next.push(q);
          }
        }
        front=next;
      }
    }
    const anchors=new Map();
    const boundary=q=>{
      if(values.has(q)) return values.get(q);
      // Cast shadows can have the same chroma as the exposed material. Exclude
      // them as colour donors without growing the mask across a natural outline.
      if(edge && (data[q+edge.channel]-data[q+edge.relativeTo]<edge.limit ||
          data[q+edge.relativeTo]<(edge.minAnchor??0))) return null;
      const sample=data.subarray(q,q+4);
      anchors.set(q,sample);
      return sample;
    };
    const cells=masked.map(p=>[values.get(p),[p-4,p+4,p-w*4,p+w*4].map(boundary).filter(Boolean)]);
    check(anchors.size>0,'Missing valid perimeter for allowance');
    const mean=[0,0,0,0];
    for (const value of anchors.values()) for(let c=0;c<4;c++) mean[c]+=value[c]/anchors.size;
    for (const value of values.values()) for(let c=0;c<4;c++) value[c]=mean[c];
    for(let k=0;k<240;k++) {
      let diff=0;
      for (const [col,neighbors] of cells) {
        if(!neighbors.length) continue;
        for(let c=0;c<4;c++) {
          let sum=0;
          for(const n of neighbors) sum+=n[c];
          const d=sum/neighbors.length-col[c];
          col[c]+=1.7*d;
          diff=Math.max(diff,Math.abs(d));
        }
      }
      if(diff<0.015) break;
    }
    for(const [p,col] of values) for(let c=0;c<4;c++) data[p+c]=clamp(Math.round(col[c]),0,255);
  }
}

// A cuff's front lip can undulate several times on one scanline. Trace it
// in x and leave the uncut return on a separate mesh behind the limb.
function upperContour(points, im) {
  check(Array.isArray(points) && points.length >= 2 && points.every((p,i) =>
    Array.isArray(p) && p.length === 2 && p.every(Number.isFinite)
    && p[0]>=0 && p[0]<im.width && p[1]>=0 && p[1]<im.height
    && (!i || points[i-1][0]<p[0])), 'Expected [x,y] upperEdge points in increasing x order');
  const rows = points.map(([x,y])=>[x,y,y]);
  const edge = new Map();
  for (let x=Math.ceil(points[0][0]); x<=points.at(-1)[0]; ++x) edge.set(x,spanAt(rows,x)[0]);
  return edge;
}

export function cut(im, piece, alpha = [0,255]) {
  const {rows, holes=[], feather=0.8, fade=[0,0]}=piece;
  validateRows(rows);
  holes.forEach(validateRows);
  const margin = Math.ceil(feather/2);
  const x = Math.max(0,Math.floor(Math.min(...rows.map(r=>r[1])))-margin);
  const y = Math.max(0,Math.floor(rows[0][0])-1);
  const w = Math.min(im.width, Math.ceil(Math.max(...rows.map(r=>r[2])))+margin+1)-x;
  const h = Math.min(im.height, Math.ceil(rows.at(-1)[0])+2)-y;
  check(w>0 && h>0 && feather>0 && alpha[0]>=0 && alpha[1]>alpha[0] && alpha[1]<=255, 'Invalid cut '+piece.id);
  const out=blank(w,h);
  const upper=piece.upperEdge ? upperContour(piece.upperEdge,im) : null;
  const lower=piece.trim ? traceHem(im,piece.trim) : null;
  let count=0;
  for(let j=0;j<h;++j) {
    const gy=j+y;
    const span=spanAt(rows,gy);
    if(!span) continue;
    const [top,bottom]=piece.extend ?? [0,im.height-1];
    check(top>=0 && top<=bottom && bottom<im.height,'Invalid allowance on '+piece.id);
    const sampleY=clamp(gy,top,bottom);
    const skips=holes.map(hole=>spanAt(hole,gy)).filter(Boolean);
    let factor=1;
    if(fade[0]) factor*=clamp((gy-rows[0][0])/fade[0]);
    if(fade[1]) factor*=clamp((rows.at(-1)[0]-gy)/fade[1]);
    for(let i=0;i<w;++i) {
      const gx=i+x;
      let d=Math.min(gx-span[0],span[1]-gx);
      if(upper?.has(gx)) d=Math.min(d,gy-upper.get(gx));
      if(lower?.has(gx)) d=Math.min(d,lower.get(gx)-gy);
      for(const [a,b] of skips) d=Math.min(d,Math.max(a-gx,gx-b));
      if(d < -feather) continue;
      const src=(sampleY*im.width+gx)*4;
      const coverage=clamp((im.data[src+3]-alpha[0])/(alpha[1]-alpha[0]))*clamp(0.5+d/feather)*factor;
      if(coverage < 0.5/255) continue;
      const dst=(j*w+i)*4;
      out.data.set(im.data.subarray(src,src+3),dst);
      out.data[dst+3]=255*coverage;
      ++count;
    }
  }
  check(count>0, 'Empty layer '+piece.id);
  if(piece.underpaint) underpaint(out,piece.underpaint.map(rows=>rows.map(([yy,l,r])=>[yy-y,l-x,r-x])));
  return {x,y,im:out,count};
}

export function composite(dst, src, x, y) {
  for(let j=0;j<src.height;j++) for(let i=0;i<src.width;i++) {
    const p=(j*src.width+i)*4, q=((y+j)*dst.width+x+i)*4;
    const a=src.data[p+3]/255;
    if (a===0) continue;
    const b=dst.data[q+3]/255*(1-a);
    for(let c=0;c<3;c++) dst.data[q+c]=(a*src.data[p+c]+b*dst.data[q+c])/(a+b);
    dst.data[q+3]=255*(a+b);
  }
}

// Keep colour across a transparent edge for readers doing straight-alpha filtering.
// No added coverage. The atlas margin bounds all propagation to a single layer.
export function bleed(im, radius=4) {
  const {width:w, height:h, data} = im;
  const depth = new Uint8Array(w*h);
  let front=[];
  for(let i=0;i<depth.length;i++) if(data[i*4+3]) depth[i]=1;
  for(let i=w+1;i<depth.length-w-1;i++) {
    if(depth[i] && !(depth[i-1]&&depth[i+1]&&depth[i-w]&&depth[i+w])) front.push(i);
  }
  for(let d=0;d<radius;d++) {
    const next=[];
    for (const p of front) for(const q of [p-w,p-1,p+1,p+w]) {
      if(q<0 || q>=depth.length || depth[q] || Math.abs(q%w-p%w)>1) continue;
      depth[q]=1;
      for(let c=0;c<3;c++) data[q*4+c]=data[p*4+c];
      next.push(q);
    }
    front=next;
  }
}

// A fixed non-rotating MaxRects layout. Ties are resolved by input index, then coordinates.
export function pack(items, size=2048, pad=8) {
  const free = [[0,0,size,size]];
  const sorted = items.map(({im:{width,height}},n)=>({w:width+2*pad,h:height+2*pad,n}))
    .sort((a,b)=>Math.max(b.w,b.h)-Math.max(a.w,a.h)||b.w*b.h-a.w*a.h||a.n-b.n);
  const dest=[];
  for(const {w,h,n} of sorted) {
    const room=free.filter(([, ,a,b])=>w<=a && h<=b)
      .sort(([x,y,a,b],[u,v,c,d])=>Math.min(a-w,b-h)-Math.min(c-w,d-h)||a*b-c*d||y-v||x-u)[0];
    check(room, 'Atlas full at piece '+n+' (increase size or split recipe)');
    const [x,y]=room;
    dest[n]=[x+pad,y+pad];
    const parts=[];
    for(const [u,v,a,b] of free) {
      if(x>=u+a||x+w<=u||y>=v+b||y+h<=v) {parts.push([u,v,a,b]);continue;}
      if(x>u) parts.push([u,v,x-u,b]);
      if(x+w<u+a) parts.push([x+w,v,u+a-x-w,b]);
      if(y>v) parts.push([u,v,a,y-v]);
      if(y+h<v+b) parts.push([u,y+h,a,v+b-y-h]);
    }
    free.length=0;
    for(const [i,[u,v,a,b]] of parts.entries()) {
      if(!parts.some(([X,Y,W,H],j)=>j!==i && X<=u && Y<=v && X+W>=u+a && Y+H>=v+b &&
        (a*b<W*H||j<i))) free.push([u,v,a,b]);
    }
  }
  return dest;
}

function source(file, sha256) {
  const bytes=fs.readFileSync(file);
  const digest=hash(bytes);
  if(sha256) check(sha256===digest, 'Source image changed: '+path.basename(file));
  const im=PNG.sync.read(bytes);
  return {im, digest};
}

export function build(recipe, dir, out) {
  const {version, sheets, rig, atlasSize=2048}=recipe;
  check(version===1 && sheets.length && rig.selector && plainId.test(rig.selector.id), 'Unsupported recipe');
  check([256,512,1024,2048,4096].includes(atlasSize), 'Unsupported atlas size');
  const ids=new Set(), layers=[], documents=[];
  const files=new Map();
  function save(name,bytes) {
    check(!files.has(name), 'Duplicate output '+name);
    files.set(name,bytes);
    return hash(bytes);
  }
  for(const sheet of sheets) {
    const adjust=toneTransform(sheet.tone);
    check(plainId.test(sheet.id), 'Invalid sheet id');
    const {im,digest}=source(path.resolve(dir,sheet.file),sheet.sha256);
    if(sheet.size) check(sheet.size[0]===im.width && sheet.size[1]===im.height,'Unexpected image dimensions');
    if(sheet.underpaint) underpaint(im,sheet.underpaint,sheet.edge);
    // Keep the sheet layout and all unchanged pieces identical during a localized redraw.
    const variants=new Map();
    function material(art) {
      if(art===undefined) return im;
      check(art && typeof art.file==='string' && /^[a-f0-9]{64}$/.test(art.sha256),
        'Expected a pinned replacement for '+sheet.id);
      const key=JSON.stringify([art.file,art.sha256]);
      if(!variants.has(key)){
        const next=source(path.resolve(dir,art.file),art.sha256).im;
        check(next.width===im.width && next.height===im.height,'Misaligned replacement for '+sheet.id);
        if(sheet.underpaint) underpaint(next,sheet.underpaint,sheet.edge);
        variants.set(key,next);
      }
      return variants.get(key);
    }
    const merged=blank(im.width,im.height), children=[];
    for(const piece of sheet.pieces) {
      check(plainId.test(piece.id)&&!ids.has(piece.id),'Duplicate or invalid piece '+piece.id);
      ids.add(piece.id);
      const layer=cut(material(piece.art),piece,piece.alpha || sheet.alpha);
      const {x,y,im:part}=layer;
      tonePanel(part,y,adjust);
      const [sx,sy,tx,ty]=piece.transform || sheet.transform;
      check([sx,sy,tx,ty].every(Number.isFinite)&&sx>0&&sy>0,'Missing sheet registration');
      const filename=piece.id+'.png';
      const meta={id:piece.id,sheet:sheet.id,file:filename,sha256:save(filename,png(part)),
        rect:[x,y,part.width,part.height],canvas:[sx,sy,tx+x*sx,ty+y*sy],rig:piece.rig};
      layers.push({im:part,meta});
      children.push({name:piece.id,left:x,top:y,imageData:part});
      composite(merged,part,x,y);
    }
    const psd=sheet.id+'.psd';
    const psdHash=save(psd,writePsdBuffer({width:im.width,height:im.height,imageData:merged,children},
      {generateThumbnail:false,noBackground:true}));
    save(sheet.id+'.preview.png',png(merged));
    documents.push({id:sheet.id,file:psd,sha256:psdHash,source:digest,size:[im.width,im.height],tone:sheet.tone});
  }
  const pos=pack(layers,atlasSize);
  const atlas=blank(atlasSize,atlasSize);
  layers.forEach(({im,meta},i)=>{meta.atlas=pos[i]; composite(atlas,im,...pos[i]);});
  bleed(atlas);
  const result={version,rig,documents,atlas:{file:'atlas.png',size:atlasSize,sha256:save('atlas.png',png(atlas))},
    layers:layers.map(l=>l.meta)};
  save('layers.json',JSON.stringify(result,null,2)+'\n');
  fs.mkdirSync(out,{recursive:false});
  for(const [name,bytes] of files) fs.writeFileSync(path.join(out,name),bytes,{flag:'wx'});
  return result;
}

if(process.argv[1] && pathToFileURL(process.argv[1]).href===import.meta.url) {
  const [file,out]=process.argv.slice(2);
  if(!file||!out) throw new Error('node layers.mjs RECIPE.json NEW_DIRECTORY');
  const result=build(JSON.parse(fs.readFileSync(file,'utf8')),path.dirname(file),out);
  console.log(JSON.stringify({sheets:result.documents.length,pieces:result.layers.length,
    atlasPx:result.atlas.size,sha256:result.atlas.sha256}));
}
