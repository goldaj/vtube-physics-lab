"""Vérification indépendante des manifestes assemblés et des sorties du film."""

import json
from pathlib import Path
import sys
import numpy as np
from dynamique import prepare
from lecteur import viewer, read, digest
from assembler import asset

# Exercise the physics object loaded by PIXI from each actual manifest.
# Neither the texture cache alias of the film nor Engine.create is used here.
LOAD = """async ({name,ids,rows,times})=>{
    const model=await PIXI.live2d.Live2DModel.from('/experiment/'+name+'.model3.json',{
        autoUpdate:false, autoInteract:false, motionPreload:"NONE"});
    model.autoUpdate=false;
    PIXI.Ticker.shared.stop();
    stageApp.stop();
    window.candidate=model;
    checkRig();
    const system=model.internalModel, core=system.coreModel;
    const par=core.getModel().parameters;
    const def=par.defaultValues.slice(),buf=par.values;
    def[par.ids.indexOf("ParamJadeOutfit")]=3;
    def[par.ids.indexOf("ParamJadeHairStyle")]=0;
    const index=ids.map(k=>par.ids.indexOf(k)),res=[];
    if(!system.physics||index.some(n=>n<0)||model.textures.some(t=>!t.valid))
      throw Error("Incomplete runtime package");
    for(let i=0;i<times.length;i++){
        buf.set(def);
        for(let j=0;j<index.length;j++)buf[index[j]]=rows[i][j];
        system.physics.evaluate(core,times[i]-(times[i-1]?? -times[1]));
        core.update();
        res.push(Array.from(buf));
    }
    return {poses:res,textures:model.textures.length,params:Array.from(par.ids)};
}"""


def main(repo, sdk, chromium, bundle, data):
    validation = {}
    with np.load(data / "test60.npz") as tr:
        for i, k in enumerate(("A1", "A2", "B")):
            manifest = asset(bundle, k + ".model3.json")
            refs = read(manifest)["FileReferences"]
            expected = np.column_stack((tr["common"], tr["signals"][:, i]))
            with viewer(repo, sdk, chromium, bundle, studio=True) as page:
                prepare(page)
                result = page.evaluate(
                    LOAD,
                    dict(
                        name=k,
                        ids=tr["inputs"].tolist(),
                        rows=tr["source"].tolist(),
                        times=tr["t"].tolist(),
                    ),
                )
                assert result["params"] == tr["ids"].tolist() and result["textures"] == 5
                values = np.asarray(result["poses"])
                assert values.shape == expected.shape
                delta = np.max(abs(values - expected))
                validation[k] = dict(
                    model=digest(manifest),
                    physics=digest(asset(bundle, refs["Physics"])),
                    maxError=float(delta),
                    n=len(values),
                    channels=values.shape[1],
                    textures=result["textures"],
                )
                print(k, values.shape, "maximum", delta, flush=True)
                assert delta < 1e-5
    (data / "recette.json").write_text(
        json.dumps(validation, indent=2, allow_nan=False) + "\n", "utf-8"
    )


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
