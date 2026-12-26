package org.vtubephysicslab.gesture;

import java.io.BufferedInputStream;
import java.io.DataInputStream;
import java.io.FileInputStream;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import org.json.JSONArray;
import org.json.JSONObject;

/** Offline reader conformance. Never installed on the user's device. */
public final class Compare implements MotionRig.Input {
    private static final List<String> STATUS=Arrays.asList("started","confirmed","interrupted","unavailable");
    private final Map<String,Integer> ids=new HashMap<>();
    private final float[][] v, uv;
    private final short[][] tri;
    private final int[] z,tex;
    private final float[] alpha;
    private final float scale;
    private final String prefix;
    private final DataInputStream expected;
    private long values;
    private int frame, mesh;
    private float max;

    static float[] floats(JSONArray a) {
        float[] f=new float[a.length()];
        for (int i=0;i<f.length;i++) f[i]=(float)a.getDouble(i);
        return f;
    }
    Compare(JSONObject sample,DataInputStream src) {
        expected=src;
        scale=(float) sample.getJSONObject("info").getDouble("PixelsPerUnit");
        prefix=sample.getString("prefix");
        JSONArray geo=sample.getJSONArray("geo");
        int n=geo.length();
        v=new float[n][]; uv=new float[n][]; tri=new short[n][];
        z=new int[n]; tex=new int[n];alpha=new float[n];
        for(int i=0;i<n;i++) {
            JSONObject obj=geo.getJSONObject(i);
            ids.put(prefix+obj.getString("n"),i);
            v[i]=floats(obj.getJSONArray("v"));uv[i]=floats(obj.getJSONArray("uv"));
            JSONArray indices=obj.getJSONArray("tri");
            tri[i]=new short[indices.length()];
            for(int j=0;j<indices.length();j++) tri[i][j]=(short)indices.getInt(j);
            z[i]=obj.getInt("z"); tex[i]=obj.getInt("tex");alpha[i]=(float)obj.getDouble("o");
        }
    }
    public int count(){return v.length;}
    public int index(String name){return ids.getOrDefault(name,-1);}
    public float[] vertices(int i){return v[i];}
    public float[] uv(int i){return uv[i];}
    public short[] triangles(int i){return tri[i];}
    public boolean visible(int i){return alpha[i]>.001;}
    public float opacity(int i){return alpha[i];}
    public int[] order(){return z;}
    void check(float actual,float tolerance,String field) throws IOException {
        float target=expected.readFloat(),delta=Math.abs(actual-target);
        if (!(delta<=tolerance)) throw new AssertionError("event "+frame+" mesh "+mesh+" "+field+
            " expected "+target+" got "+actual+" gap "+delta);
        if(field.equals("vertex"))max=Math.max(max,delta*scale);
        values++;
    }
    void test(JSONObject scene)throws Exception {
        MotionRig rig=new MotionRig(this,scene.getJSONObject("data"),2000);
        List<String> stages=new ArrayList<>();
        JSONArray events=scene.getJSONArray("events");
        for(frame=0;frame<events.length();frame++){
            JSONObject e=events.getJSONObject(frame);
            long now=e.getLong("at");
            JSONObject look=e.optJSONObject("alpha");
            if(look!=null)for(String name:look.keySet())alpha[index(prefix+name)]=(float)look.getDouble(name);
            String action=e.optString("action");
            if(action.equals("reset")||action.equals("stop")) rig.player.stop(now,action.equals("reset"));
            if(action.equals("start")&&!rig.player.start(e.getString("id"),e.getString("side"),now,false,
                    e.optBoolean("hold"),stages::add))throw new AssertionError("start refused");
            rig.step(now,e.optBoolean("voice"),e.optBoolean("tight"));
            int[] stack=rig.ranks();
            check(stages.size(),0,"receipts");
            for(String status:stages)check(STATUS.indexOf(status),0,"status");
            stages.clear();
            check(rig.player.inertiaX,.0001f,"inertiaX");check(rig.player.inertiaY,.0001f,"inertiaY");
            for(mesh=0;mesh<count();mesh++){
                check(stack[mesh],0,"order");check(rig.visible(mesh)?1:0,0,"visible");
                check(rig.opacity(mesh),.00001f,"alpha");
                check(rig.palm(mesh)?rig.atlas:tex[rig.source(mesh)],0,"texture");
                if(rig.opacity(mesh)<=.001)continue;
                float[] pts=rig.vertices(mesh,false),uvs=rig.uv(mesh,false);
                short[] indices=rig.triangles(mesh,false);
                if (pts.length>rig.vertices(mesh,true).length||uvs.length>rig.uv(mesh,true).length
                  ||indices.length>rig.triangles(mesh,true).length)throw new AssertionError("SDK buffer underestimated");
                check(pts.length,0,"v");for(float x:pts)check(x,.02f/scale,"vertex");
                check(uvs.length,0,"uv");for(float f:uvs)check(f,.000001f,"uv");
                check(indices.length,0,"tri");for(short i:indices)check(i&0xffff,0,"tri");
            }
        }
        if(expected.read()!=-1)throw new AssertionError("trailing sample stream");
        System.out.println(new JSONObject().put("events",frame).put("values",values).put("maxVertexErrorPx",max));
    }
    public static void main(String[] args)throws Exception{
        JSONObject input=new JSONObject(new String(Files.readAllBytes(Paths.get(args[0])),StandardCharsets.UTF_8));
        try(DataInputStream src=new DataInputStream(new BufferedInputStream(new FileInputStream(args[1])))){
            new Compare(input.getJSONObject("sample"),src).test(input);
        }
    }
}
