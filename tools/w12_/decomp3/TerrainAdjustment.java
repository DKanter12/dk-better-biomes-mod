package net.minecraft.world.level.levelgen.structure;

import com.mojang.serialization.Codec;
import net.minecraft.util.StringRepresentable;

public enum TerrainAdjustment implements StringRepresentable {
   NONE("none"),
   BURY("bury"),
   BEARD_THIN("beard_thin"),
   BEARD_BOX("beard_box");

   public static final Codec<net.minecraft.world.level.levelgen.structure.TerrainAdjustment> CODEC = StringRepresentable.fromEnum(
      net.minecraft.world.level.levelgen.structure.TerrainAdjustment::values
   );
   private final String id;

   private TerrainAdjustment(String string2) {
      this.id = string2;
   }

   public String getSerializedName() {
      return this.id;
   }
}
