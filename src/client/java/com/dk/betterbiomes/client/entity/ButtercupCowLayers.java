package com.dk.betterbiomes.client.entity;

import com.dk.betterbiomes.BetterBiomesMod;
import net.fabricmc.api.EnvType;
import net.fabricmc.api.Environment;
import net.fabricmc.fabric.api.client.rendering.v1.EntityModelLayerRegistry;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.resources.ResourceLocation;

/**
 * Модельный слой лютиковой коровы под канвас текстуры 64x64.
 *
 * <p>Игрок рисует корову в редакторе с холстом 64x64 (рисунок занимает верхние
 * 32 строки — ванильную UV-сетку коровы, низ холста пустой/служебный). Ванильный
 * слой {@code ModelLayers.COW} нормирует UV по высоте 32, поэтому на текстуре
 * высотой 64 модель растягивала бы весь холст на корову (рисунок «плющило»).
 * Здесь — точная копия ванильной сетки кубов (CowModel.createBodyLayer, mojmap
 * 1.20.1, см. tools/w9_cow/ref/decomp/CowModel.java), но с нормировкой UV по
 * высоте 64: модель семплит верхнюю половину холста пиксель-в-пиксель, файл
 * игрока при этом остаётся нетронутым (никаких обрезаний png).
 */
@Environment(EnvType.CLIENT)
public final class ButtercupCowLayers {

    public static final ModelLayerLocation COW_64 =
            new ModelLayerLocation(new ResourceLocation(BetterBiomesMod.MOD_ID, "buttercup_cow"), "main64");

    private ButtercupCowLayers() {
    }

    public static void register() {
        EntityModelLayerRegistry.registerModelLayer(COW_64, ButtercupCowLayers::createBodyLayer64);
    }

    /** Ванильная сетка кубов коровы, UV-нормировка по холсту 64x64. */
    public static LayerDefinition createBodyLayer64() {
        MeshDefinition meshDefinition = new MeshDefinition();
        PartDefinition partDefinition = meshDefinition.getRoot();
        partDefinition.addOrReplaceChild(
                "head",
                CubeListBuilder.create()
                        .texOffs(0, 0)
                        .addBox(-4.0F, -4.0F, -6.0F, 8.0F, 8.0F, 6.0F)
                        .texOffs(22, 0)
                        .addBox("right_horn", -5.0F, -5.0F, -4.0F, 1.0F, 3.0F, 1.0F)
                        .texOffs(22, 0)
                        .addBox("left_horn", 4.0F, -5.0F, -4.0F, 1.0F, 3.0F, 1.0F),
                PartPose.offset(0.0F, 4.0F, -8.0F));
        partDefinition.addOrReplaceChild(
                "body",
                CubeListBuilder.create()
                        .texOffs(18, 4).addBox(-6.0F, -10.0F, -7.0F, 12.0F, 18.0F, 10.0F)
                        .texOffs(52, 0).addBox(-2.0F, 2.0F, -8.0F, 4.0F, 6.0F, 1.0F),
                PartPose.offsetAndRotation(0.0F, 5.0F, 2.0F, (float) (Math.PI / 2), 0.0F, 0.0F));
        CubeListBuilder leg = CubeListBuilder.create().texOffs(0, 16).addBox(-2.0F, 0.0F, -2.0F, 4.0F, 12.0F, 4.0F);
        partDefinition.addOrReplaceChild("right_hind_leg", leg, PartPose.offset(-4.0F, 12.0F, 7.0F));
        partDefinition.addOrReplaceChild("left_hind_leg", leg, PartPose.offset(4.0F, 12.0F, 7.0F));
        partDefinition.addOrReplaceChild("right_front_leg", leg, PartPose.offset(-4.0F, 12.0F, -6.0F));
        partDefinition.addOrReplaceChild("left_front_leg", leg, PartPose.offset(4.0F, 12.0F, -6.0F));
        return LayerDefinition.create(meshDefinition, 64, 64);
    }
}
