package com.dk.betterbiomes.client.entity;

import com.dk.betterbiomes.entity.ModEntities;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.rendering.v1.EntityRendererRegistry;

/**
 * Client-entrypoint волны 8: регистрация рендереров сущностей мода.
 * Ванильный EntityRenderers.register в mojmap 1.20.1 приватный,
 * поэтому используется Fabric EntityRendererRegistry.
 */
public class EntityRenderersMod implements ClientModInitializer {

    @Override
    public void onInitializeClient() {
        ButtercupCowLayers.register();
        EntityRendererRegistry.register(ModEntities.BUTTERCUP_COW, ButtercupCowRenderer::new);
    }
}
