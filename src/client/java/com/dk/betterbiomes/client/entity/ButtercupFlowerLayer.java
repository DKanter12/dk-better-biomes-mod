package com.dk.betterbiomes.client.entity;

import com.dk.betterbiomes.block.ModBlocks;
import com.dk.betterbiomes.entity.ButtercupCow;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.fabricmc.api.EnvType;
import net.fabricmc.api.Environment;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.CowModel;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.block.BlockRenderDispatcher;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Объёмные лютики на лютиковой корове — структурный клон 1:1 ванильного
 * MushroomCowMushroomLayer (декомпиляция: tools/w9_cow/ref/decomp/MushroomCowMushroomLayer.java).
 *
 * Ваниль рисует грибы муушрума НЕ ModelPart-боксами, а реальными block-моделями
 * через BlockRenderDispatcher.renderSingleBlock в трёх позах (2 на спине + 1 на
 * макушке, scale(-1,-1,1) «ставит» блок вертикально, т.к. y блока вверх, а y
 * pose-пространства модели вниз). Мы повторяем тот же механизм с нашим блоком
 * лютика (cross-модель block/buttercup.json): цветы пиксель-в-пиксель те же, что
 * в мире, и стоят на спине/макушке ровно как ванильные грибы (низ куба/креста —
 * y≈2.4px модели = поверхность спины коровы, top body box y=2px).
 *
 * Как и у ванили: у телят цветов нет (!isBaby()); стрижка у нас превращает
 * корову в обычную (ButtercupCow.shear), поэтому «постриженного» состояния нет —
 * слой рендерится всегда для взрослых особей. Невидимость/свечение — как ваниль:
 * невидимая корова не рисуется, кроме случая glowing-контур (outline RenderType).
 */
@Environment(EnvType.CLIENT)
public class ButtercupFlowerLayer extends RenderLayer<ButtercupCow, CowModel<ButtercupCow>> {

    private final BlockRenderDispatcher blockRenderer;

    public ButtercupFlowerLayer(RenderLayerParent<ButtercupCow, CowModel<ButtercupCow>> renderLayerParent,
                                BlockRenderDispatcher blockRenderDispatcher) {
        super(renderLayerParent);
        this.blockRenderer = blockRenderDispatcher;
    }

    @Override
    public void render(PoseStack poseStack, MultiBufferSource multiBufferSource, int packedLight,
                       ButtercupCow buttercupCow, float limbSwing, float limbSwingAmount, float partialTick,
                       float ageInTicks, float netHeadYaw, float headPitch) {
        if (!buttercupCow.isBaby()) {
            Minecraft minecraft = Minecraft.getInstance();
            boolean glowingOutline = minecraft.shouldEntityAppearGlowing(buttercupCow) && buttercupCow.isInvisible();
            if (!buttercupCow.isInvisible() || glowingOutline) {
                BlockState blockState = ModBlocks.BUTTERCUP.defaultBlockState();
                int packedOverlay = LivingEntityRenderer.getOverlayCoords(buttercupCow, 0.0F);
                BakedModel bakedModel = this.blockRenderer.getBlockModel(blockState);

                // Цветок №1 — на спине справа (поза ванильного гриба №1).
                poseStack.pushPose();
                poseStack.translate(0.2F, -0.35F, 0.5F);
                poseStack.mulPose(Axis.YP.rotationDegrees(-48.0F));
                poseStack.scale(-1.0F, -1.0F, 1.0F);
                poseStack.translate(-0.5F, -0.5F, -0.5F);
                this.renderButtercupBlock(poseStack, multiBufferSource, packedLight, glowingOutline,
                        blockState, packedOverlay, bakedModel);
                poseStack.popPose();

                // Цветок №2 — на спине слева/ближе к заду (поза ванильного гриба №2).
                poseStack.pushPose();
                poseStack.translate(0.2F, -0.35F, 0.5F);
                poseStack.mulPose(Axis.YP.rotationDegrees(42.0F));
                poseStack.translate(0.1F, 0.0F, -0.6F);
                poseStack.mulPose(Axis.YP.rotationDegrees(-48.0F));
                poseStack.scale(-1.0F, -1.0F, 1.0F);
                poseStack.translate(-0.5F, -0.5F, -0.5F);
                this.renderButtercupBlock(poseStack, multiBufferSource, packedLight, glowingOutline,
                        blockState, packedOverlay, bakedModel);
                poseStack.popPose();

                // Цветок №3 — на макушке, следует за поворотом головы (поза ванильного гриба №3).
                poseStack.pushPose();
                this.getParentModel().getHead().translateAndRotate(poseStack);
                poseStack.translate(0.0F, -0.7F, -0.2F);
                poseStack.mulPose(Axis.YP.rotationDegrees(-78.0F));
                poseStack.scale(-1.0F, -1.0F, 1.0F);
                poseStack.translate(-0.5F, -0.5F, -0.5F);
                this.renderButtercupBlock(poseStack, multiBufferSource, packedLight, glowingOutline,
                        blockState, packedOverlay, bakedModel);
                poseStack.popPose();
            }
        }
    }

    /** Как ванильный renderMushroomBlock: outline-контур для glowing, иначе renderSingleBlock. */
    private void renderButtercupBlock(PoseStack poseStack, MultiBufferSource multiBufferSource, int packedLight,
                                      boolean glowingOutline, BlockState blockState, int packedOverlay,
                                      BakedModel bakedModel) {
        if (glowingOutline) {
            this.blockRenderer
                    .getModelRenderer()
                    .renderModel(
                            poseStack.last(),
                            multiBufferSource.getBuffer(RenderType.outline(TextureAtlas.LOCATION_BLOCKS)),
                            blockState, bakedModel, 0.0F, 0.0F, 0.0F, packedLight, packedOverlay
                    );
        } else {
            this.blockRenderer.renderSingleBlock(blockState, poseStack, multiBufferSource, packedLight, packedOverlay);
        }
    }
}
