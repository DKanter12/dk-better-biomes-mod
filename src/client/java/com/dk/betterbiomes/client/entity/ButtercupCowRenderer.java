package com.dk.betterbiomes.client.entity;

import com.dk.betterbiomes.BetterBiomesMod;
import com.dk.betterbiomes.entity.ButtercupCow;
import net.minecraft.client.model.CowModel;
import net.minecraft.client.model.geom.ModelLayers;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.resources.ResourceLocation;

/**
 * Рендер лютиковой коровы: стандартная модель коровы + своя текстура
 * + объёмные лютики на спине/макушке (ButtercupFlowerLayer, по образцу
 * ванильного MushroomCowMushroomLayer у муушрума).
 */
public class ButtercupCowRenderer extends MobRenderer<ButtercupCow, CowModel<ButtercupCow>> {

    private static final ResourceLocation TEXTURE =
            new ResourceLocation(BetterBiomesMod.MOD_ID, "textures/entity/cow/buttercup_cow.png");

    public ButtercupCowRenderer(EntityRendererProvider.Context context) {
        super(context, new CowModel<>(context.bakeLayer(ModelLayers.COW)), 0.7F);
        this.addLayer(new ButtercupFlowerLayer(this, context.getBlockRenderDispatcher()));
    }

    @Override
    public ResourceLocation getTextureLocation(ButtercupCow entity) {
        return TEXTURE;
    }
}
