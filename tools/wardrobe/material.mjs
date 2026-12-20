/** Register a second drawing on exported, fixed UVs. No Cubism file is rewritten. */
import fs from 'node:fs';
import {pathToFileURL} from 'node:url';
import {PNG} from 'pngjs';
import {hash} from './layers.mjs';
import {toneTransform} from './tone.mjs';

const requireThat = (ok, msg) => { if (!ok) throw new Error(msg); };
const clamp = (n, low, high) => Math.min(high, Math.max(low, n));
const mix = (a,b,t) => a+(b-a)*t;
const inside = (a,b,t) => clamp((t-a)/(b-a), 0, 1);
const channel = n => clamp(Math.round(n),0,255);

// Each row is [targetY, sourceY, targetX0, sourceX0, targetX1, sourceX1, ...].
// Interpolate anchors vertically, then across a scanline. Clamp at the edges
// rather than sampling into a neighbour on the source sheet.
function validate(rows) {
  requireThat(Array.isArray(rows) && rows.length>=2, 'Need at least two rows');
  const n=rows[0].length;
  rows.forEach((row,i)=>{
    requireThat(n>=6 && n%2===0 && row.length===n && row.every(Number.isFinite), 'Invalid anchors');
    for(let j=0;j<2;j++) {
      if(i) requireThat(row[j]>rows[i-1][j], 'Folded rows');
      for(let k=4+j;k<n;k+=2) requireThat(row[k]>row[k-2], 'Folded columns');
    }
  });
}
function lineAt(rows,y) {
  let i=1;
  while(i<rows.length-1 && y>rows[i][0]) i++;
  const a=rows[i-1], b=rows[i], t=inside(a[0],b[0],y);
  return a.map((v,k)=>mix(v,b[k],t));
}
function sourceX(line,x) {
  let i=4;
  while(i<line.length-2 && x>line[i]) i+=2;
  return mix(line[i-1],line[i+1],inside(line[i-2],line[i],x));
}
function sample(im,x,y,c) {
  const x0=Math.floor(x),y0=Math.floor(y), x1=Math.min(x0+1,im.width-1),y1=Math.min(y0+1,im.height-1);
  const get=(i,j)=>im.data[4*(j*im.width+i)+c];
  return mix(mix(get(x0,y0),get(x1,y0),x-x0),mix(get(x0,y1),get(x1,y1),x-x0),y-y0);
}
function weight(fade,y) {
  if(!fade) return 1;
  const [a,b,c,d]=fade;
  requireThat(fade.length===4 && fade.every(Number.isFinite) && a<b && b<=c && c<d,'Invalid fade');
  const t=inside(a,b,y)*(1-inside(c,d,y));
  return t*t*(3-2*t);
}

export function register(atlas,source,layout,recipe) {
  requireThat(layout.atlas.size===atlas.width && atlas.width===atlas.height, 'Atlas size mismatch');
  requireThat(recipe.version===1 && recipe.maps?.length && Array.isArray(recipe.clear??[]), 'Bad material');
  const changes=new Map();
  function assign(id,config) {
    requireThat(!changes.has(id), 'Duplicate panel '+id);
    changes.set(id,config);
  }
  for(const id of recipe.clear??[]) assign(id,null);
  for(const spec of recipe.maps) {
    validate(spec.rows);
    const bias=spec.bias??[0,0,0];
    requireThat(bias.length===3 && bias.every(Number.isFinite),'Bad colour offset');
    for(const row of spec.rows) {
      requireThat(row[1]>=0 && row[1]<source.height && row[3]>=0 && row.at(-1)<source.width, 'Outside sheet');
    }
    for(const id of spec.pieces) assign(id,{...spec,bias});
  }
  const pixels=Buffer.from(atlas.data);
  const grades=new Map((layout.documents??[]).map(doc=>[doc.id,toneTransform(doc.tone)]));
  const color=new Uint8Array(3);
  const touched=[];
  for(const {id,sheet,rect,atlas:[u,v]} of layout.layers) {
    if(!changes.has(id)) continue;
    const cfg=changes.get(id);
    const adjust=grades.get(sheet);
    changes.delete(id);
    const [left,top,w,h]=rect;
    requireThat([...rect,u,v].every(Number.isInteger) && w>0 && h>0 && u>=0 && v>=0 &&
      u+w<=atlas.width && v+h<=atlas.height,'Invalid rectangle '+id);
    let count=0;
    for(let j=0;j<h;j++) {
      const y=top+j;
      const line=cfg && lineAt(cfg.rows,y);
      const blend=cfg && weight(cfg.fade,y), alpha=cfg && weight(cfg.opacity,y);
      if(cfg && blend===0 && alpha===1) continue;
      for(let i=0;i<w;i++) {
        const p=4*((v+j)*atlas.width+u+i);
        if(!cfg) { pixels.fill(0,p,p+4); continue; }
        if(!pixels[p+3]) continue;
        const x=sourceX(line,left+i);
        if(blend>0 && alpha>0) requireThat(sample(source,x,line[1],3)>=254, 'Transparent source on '+id);
        if(adjust) {
          // The SDK page is already graded. Match the incoming sample once, before the fade.
          for(let c=0;c<3;c++) color[c]=channel(sample(source,x,line[1],c)+cfg.bias[c]);
          adjust(color,0,y);
        }
        for(let c=0;c<3;c++) {
          const value=adjust ? color[c] : sample(source,x,line[1],c)+cfg.bias[c];
          pixels[p+c]=channel(mix(pixels[p+c],value,blend));
        }
        pixels[p+3]=channel(pixels[p+3]*alpha);
        count++;
      }
    }
    requireThat(!cfg || count>0, 'No coverage on '+id);
    touched.push(id);
  }
  requireThat(!changes.size,'Missing panel '+[...changes.keys()].join(','));
  return {image:{data:pixels,width:atlas.width,height:atlas.height},touched};
}

if(process.argv[1] && pathToFileURL(process.argv[1]).href===import.meta.url) {
  const [map,layoutFile,texture,drawing,output]=process.argv.slice(2);
  if(!output) throw new Error('node material.mjs MAP.json LAYERS.json ATLAS.png ART.png NEW.png');
  const spec=JSON.parse(fs.readFileSync(map,'utf8').replace(/^\uFEFF/,''));
  function checked(file,sha) {
    const bytes=fs.readFileSync(file);
    requireThat(hash(bytes)===sha,'Input digest mismatch');
    return bytes;
  }
  const layout=JSON.parse(checked(layoutFile,spec.layoutSha256));
  const result=register(PNG.sync.read(checked(texture,spec.textureSha256)),
    PNG.sync.read(checked(drawing,spec.artSha256)),layout,spec);
  const data=PNG.sync.write(result.image);
  fs.writeFileSync(output,data,{flag:'wx'});
  console.log(JSON.stringify({pieces:result.touched.length,sha256:hash(data),bytes:data.length}));
}
