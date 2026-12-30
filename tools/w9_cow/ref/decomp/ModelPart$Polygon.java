package net.minecraft.client.model.geom;

import net.fabricmc.api.EnvType;
import net.fabricmc.api.Environment;
import net.minecraft.client.model.geom.ModelPart.Vertex;
import net.minecraft.core.Direction;
import org.joml.Vector3f;

@Environment(EnvType.CLIENT)
public class ModelPart$Polygon {
   public final Vertex[] vertices;
   public final Vector3f normal;

   public ModelPart$Polygon(Vertex[] vertexs, float f, float g, float h, float i, float j, float k, boolean bl, Direction direction) {
      this.vertices = vertexs;
      float l = 0.0F / j;
      float m = 0.0F / k;
      vertexs[0] = vertexs[0].remap(h / j - l, g / k + m);
      vertexs[1] = vertexs[1].remap(f / j + l, g / k + m);
      vertexs[2] = vertexs[2].remap(f / j + l, i / k - m);
      vertexs[3] = vertexs[3].remap(h / j - l, i / k - m);
      if (bl) {
         int n = vertexs.length;

         for (int o = 0; o < n / 2; o++) {
            Vertex vertex = vertexs[o];
            vertexs[o] = vertexs[n - 1 - o];
            vertexs[n - 1 - o] = vertex;
         }
      }

      this.normal = direction.step();
      if (bl) {
         this.normal.mul(-1.0F, 1.0F, 1.0F);
      }
   }
}
