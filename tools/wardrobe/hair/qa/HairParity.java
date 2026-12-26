import org.json.JSONArray;
import org.json.JSONObject;
import org.vtubephysicslab.hair.StrandRig;

import java.io.BufferedOutputStream;
import java.io.DataOutputStream;
import java.nio.charset.StandardCharsets;

/** Local JVM reference run for parity.mjs. Never included in the exported player. */
public final class HairParity {
    public static void main(String[] args) throws Exception {
        JSONObject job =
                new JSONObject(new String(System.in.readAllBytes(), StandardCharsets.UTF_8));
        JSONObject data = job.getJSONObject("data");
        StrandRig rig = new StrandRig(data);
        JSONArray frames = job.getJSONArray("frames");
        float[][] src = new float[rig.panels.length][];
        try (DataOutputStream out = new DataOutputStream(new BufferedOutputStream(System.out))) {
            for (int j = 0; j < src.length; j++) {
                StrandRig.Panel p = rig.panels[j];
                JSONArray s = job.getJSONArray("sources").getJSONArray(j);
                src[j] = new float[s.length()];
                for (int i = 0; i < s.length(); i++) src[j][i] = (float) s.getDouble(i);
                out.writeInt(p.count);
                out.writeInt(p.uv.length);
                for (float v : p.uv) out.writeFloat(v);
                out.writeInt(p.indices.length);
                for (short v : p.indices) out.writeShort(v);
            }
            for (int k = 0; k < frames.length(); k++) {
                JSONArray f = frames.getJSONArray(k);
                rig.step(
                        f.getDouble(0),
                        f.getBoolean(1),
                        f.getDouble(2),
                        f.getDouble(3),
                        f.getDouble(4),
                        f.getDouble(5),
                        f.getDouble(6));
                out.writeBoolean(rig.active());
                if (rig.active()) {
                    for (int j = 0; j < src.length; j++) {
                        for (float v : rig.panels[j].pose(src[j])) out.writeFloat(v);
                    }
                }
            }
        }
    }
}
