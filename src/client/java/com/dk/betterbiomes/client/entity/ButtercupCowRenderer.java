package com.dk.betterbiomes.client.entity;

import com.dk.betterbiomes.BetterBiomesMod;
import com.dk.betterbiomes.entity.ButtercupCow;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.CowModel;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelLayers;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.resources.ResourceLocation;

import java.io.InputStream;

/**
 * Рендер лютиковой коровы: стандартная модель коровы + своя текстура
 * + объёмные лютики на спине/макушке (ButtercupFlowerLayer, по образцу
 * ванильного MushroomCowMushroomLayer у муушрума).
 *
 * <p>Слой модели выбирается по фактической высоте png игрока: холст 64x64
 * (рисунок в верхней половине) рендерится слоем {@link ButtercupCowLayers#COW_64}
 * без обрезания файла, холст 64x32 — ванильным {@code ModelLayers.COW}.
 */
public class ButtercupCowRenderer extends MobRenderer<ButtercupCow, CowModel<ButtercupCow>> {

    private static final ResourceLocation TEXTURE =
            new ResourceLocation(BetterBiomesMod.MOD_ID, "textures/entity/cow/buttercup_cow.png");

    public ButtercupCowRenderer(EntityRendererProvider.Context context) {
        super(context, new CowModel<>(context.bakeLayer(pickLayer())), 0.7F);
        this.addLayer(new ButtercupFlowerLayer(this, context.getBlockRenderDispatcher()));
    }

    /** Высота png из IHDR-заголовка: >32 — игрок рисует на холсте 64x64. */
    private static ModelLayerLocation pickLayer() {
        int height = 32;
        InputStream in = null;
        try {
            in = Minecraft.getInstance().getResourceManager().getResource(TEXTURE)
                    .map(res -> {
                        try {
                            return res.open();
                        } catch (java.io.IOException e) {
                            return null;
                        }
                    }).orElse(null);
            if (in != null) {
                byte[] hdr = in.readNBytes(24);
                if (hdr.length >= 24) {
                    height = ((hdr[20] & 0xFF) << 24) | ((hdr[21] & 0xFF) << 16)
                            | ((hdr[22] & 0xFF) << 8) | (hdr[23] & 0xFF);
                }
            }
        } catch (Exception ignored) {
            // текстура недоступна/повреждена — ванильный слой как прежде
        } finally {
            if (in != null) {
                try {
                    in.close();
                } catch (Exception ignored) {
                }
            }
        }
        return height > 32 ? ButtercupCowLayers.COW_64 : ModelLayers.COW;
    }

    @Override
    public ResourceLocation getTextureLocation(ButtercupCow entity) {
        return TEXTURE;
    }
}
